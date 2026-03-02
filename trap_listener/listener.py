"""
SNMP Trap Listener — implementación con sockets UDP puros.
Sin dependencias de pysnmp. Parsea PDUs SNMPv1/v2c manualmente
con la librería estándar de Python (struct + socket).

Flujo:
  UDP:162 → parse_snmp_trap() → POST /api/v1/traps/ingest/
"""
import os
import json
import socket
import struct
import logging
import time
import threading
import requests

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [TrapListener] %(levelname)s %(message)s'
)
logger = logging.getLogger(__name__)

API_URL     = os.environ.get('API_URL', 'http://web:8000')
API_TOKEN   = os.environ.get('LISTENER_API_TOKEN', '')
LISTEN_HOST = os.environ.get('SNMP_LISTEN_HOST', '0.0.0.0')
LISTEN_PORT = int(os.environ.get('SNMP_LISTEN_PORT', 162))


# ─── BER/TLV PARSER ──────────────────────────────────────────────────────────
def _read_length(data: bytes, pos: int):
    """Decodifica longitud BER. Retorna (length, new_pos)."""
    first = data[pos]; pos += 1
    if first & 0x80 == 0:
        return first, pos
    num_bytes = first & 0x7F
    length = int.from_bytes(data[pos:pos + num_bytes], 'big')
    return length, pos + num_bytes


def _read_tlv(data: bytes, pos: int):
    """Lee un TLV BER. Retorna (tag, value_bytes, new_pos)."""
    tag = data[pos]; pos += 1
    length, pos = _read_length(data, pos)
    value = data[pos:pos + length]
    return tag, value, pos + length


def _decode_oid(data: bytes) -> str:
    """Decodifica un OID desde bytes BER."""
    if not data:
        return '0.0'
    first = data[0]
    oid = [first // 40, first % 40]
    i = 1
    while i < len(data):
        val = 0
        while i < len(data):
            b = data[i]; i += 1
            val = (val << 7) | (b & 0x7F)
            if not (b & 0x80):
                break
        oid.append(val)
    return '.'.join(map(str, oid))


def _decode_value(tag: int, data: bytes) -> str:
    """Decodifica un valor SNMP a string legible."""
    try:
        if tag == 0x02:   # INTEGER
            return str(int.from_bytes(data, 'big', signed=True))
        elif tag == 0x04: # OCTET STRING
            try:
                return data.decode('utf-8')
            except Exception:
                return data.hex()
        elif tag == 0x05: # NULL
            return 'null'
        elif tag == 0x06: # OID
            return _decode_oid(data)
        elif tag == 0x40: # IpAddress
            return '.'.join(str(b) for b in data)
        elif tag == 0x41: # Counter32
            return str(int.from_bytes(data, 'big'))
        elif tag == 0x42: # Gauge32
            return str(int.from_bytes(data, 'big'))
        elif tag == 0x43: # TimeTicks
            return str(int.from_bytes(data, 'big'))
        elif tag == 0x44: # Opaque
            return data.hex()
        elif tag == 0x46: # Counter64
            return str(int.from_bytes(data, 'big'))
        else:
            return data.hex()
    except Exception:
        return data.hex() if data else ''


def parse_snmp_trap(data: bytes) -> dict | None:
    """
    Parsea un mensaje SNMP v1/v2c y extrae trap OID y varbinds.
    Retorna dict con {oid, varbinds} o None si no se puede parsear.
    """
    try:
        pos = 0
        # Sequence (0x30)
        tag, seq_data, _ = _read_tlv(data, pos)
        if tag != 0x30:
            return None

        pos = 0
        _, _, pos = _read_tlv(data, 0)  # outer sequence — advance past it
        # Reparse inner
        inner = seq_data
        pos = 0

        # Version
        tag, ver_data, pos = _read_tlv(inner, pos)
        version = int.from_bytes(ver_data, 'big') if tag == 0x02 else 0

        # Community string
        tag, comm_data, pos = _read_tlv(inner, pos)
        community = comm_data.decode('ascii', errors='replace') if tag == 0x04 else ''

        # PDU type
        pdu_tag = inner[pos]
        _, pdu_data, _ = _read_tlv(inner, pos)

        # SNMPv2c Trap (0xA7) or v1 Trap (0xA4)
        varbinds = {}
        trap_oid = ''

        if pdu_tag == 0xA7:  # v2c TrapPDU
            pos2 = 0
            # request-id
            _, _, pos2 = _read_tlv(pdu_data, pos2)
            # error-status
            _, _, pos2 = _read_tlv(pdu_data, pos2)
            # error-index
            _, _, pos2 = _read_tlv(pdu_data, pos2)
            # varbind list (Sequence)
            _, vbl_data, _ = _read_tlv(pdu_data, pos2)
            pos3 = 0
            while pos3 < len(vbl_data):
                try:
                    _, vb_data, pos3 = _read_tlv(vbl_data, pos3)
                    pos4 = 0
                    t_oid_tag, t_oid_data, pos4 = _read_tlv(vb_data, pos4)
                    oid_str = _decode_oid(t_oid_data) if t_oid_tag == 0x06 else ''
                    t_val_tag, t_val_data, _ = _read_tlv(vb_data, pos4)
                    val_str = _decode_value(t_val_tag, t_val_data)
                    varbinds[oid_str] = val_str
                    # snmpTrapOID.0 = 1.3.6.1.6.3.1.1.4.1.0
                    if '1.3.6.1.6.3.1.1.4.1.0' in oid_str:
                        trap_oid = val_str
                except Exception:
                    break

        elif pdu_tag == 0xA4:  # v1 TrapPDU
            pos2 = 0
            # enterprise OID
            t, enterprise_data, pos2 = _read_tlv(pdu_data, pos2)
            enterprise = _decode_oid(enterprise_data) if t == 0x06 else ''
            # agent-addr
            _, _, pos2 = _read_tlv(pdu_data, pos2)
            # generic-trap
            t, gt_data, pos2 = _read_tlv(pdu_data, pos2)
            generic_trap = int.from_bytes(gt_data, 'big') if t == 0x02 else 0
            # specific-trap
            t, st_data, pos2 = _read_tlv(pdu_data, pos2)
            specific_trap = int.from_bytes(st_data, 'big') if t == 0x02 else 0
            # time-stamp
            _, _, pos2 = _read_tlv(pdu_data, pos2)
            # Build trap OID from enterprise + specific
            trap_oid = f"{enterprise}.0.{specific_trap}" if specific_trap else f"{enterprise}.0.{generic_trap}"
            varbinds['enterprise'] = enterprise
            varbinds['generic_trap'] = str(generic_trap)
            varbinds['specific_trap'] = str(specific_trap)
            # varbind list
            try:
                _, vbl_data, _ = _read_tlv(pdu_data, pos2)
                pos3 = 0
                while pos3 < len(vbl_data):
                    _, vb_data, pos3 = _read_tlv(vbl_data, pos3)
                    pos4 = 0
                    t_oid_tag, t_oid_data, pos4 = _read_tlv(vb_data, pos4)
                    oid_str = _decode_oid(t_oid_data) if t_oid_tag == 0x06 else ''
                    t_val_tag, t_val_data, _ = _read_tlv(vb_data, pos4)
                    val_str = _decode_value(t_val_tag, t_val_data)
                    varbinds[oid_str] = val_str
            except Exception:
                pass

        return {
            'version': version,
            'community': community,
            'oid': trap_oid or 'unknown',
            'varbinds': varbinds,
        }

    except Exception as e:
        logger.debug(f"Error parseando SNMP PDU: {e}")
        return None


# ─── API POST ────────────────────────────────────────────────────────────────
def post_trap(source_ip: str, oid: str, varbinds: dict, raw_hex: str):
    """
    Envía un trap a la API.
    Filtra varbinds para remover claves vacías.
    """
    try:
        # Filtrar varbinds: remover claves vacías
        clean_varbinds = {}
        for k, v in varbinds.items():
            key_str = str(k).strip()
            if key_str:  # Solo si la clave no está vacía
                clean_varbinds[key_str] = str(v)
        
        # Si OID es desconocido, usar uno por defecto
        trap_oid = oid if (oid and oid != 'unknown') else '1.3.6.1.6.3.1.1.4.0'
        
        payload = {
            'source_ip': source_ip,
            'oid': trap_oid,
            'varbinds': clean_varbinds,
            'raw_data': raw_hex,
        }
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {API_TOKEN}',
        }
        
        logger.debug(f"Enviando payload: {payload}")
        resp = requests.post(
            f'{API_URL}/api/v1/traps/ingest/',
            json=payload,
            headers=headers,
            timeout=10,
        )
        if resp.status_code in (200, 201):
            logger.info(f"[OK] Trap → API  OID={trap_oid}  IP={source_ip}")
        else:
            logger.error(f"[ERR] API {resp.status_code}: {resp.text[:300]}")
    except requests.RequestException as e:
        logger.error(f"[ERR] POST fallido: {e}")
    except Exception as e:
        logger.error(f"[ERR] Error inesperado: {e}")


# ─── UDP LISTENER ─────────────────────────────────────────────────────────────
def start_listener():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((LISTEN_HOST, LISTEN_PORT))
    logger.info(f"Escuchando traps SNMP en {LISTEN_HOST}:{LISTEN_PORT}/udp")

    while True:
        try:
            data, addr = sock.recvfrom(65535)
            source_ip = addr[0]
            logger.info(f"Paquete UDP recibido de {source_ip} ({len(data)} bytes)")

            parsed = parse_snmp_trap(data)
            if parsed:
                t = threading.Thread(
                    target=post_trap,
                    args=(source_ip, parsed['oid'], parsed['varbinds'], data.hex()),
                    daemon=True,
                )
                t.start()
            else:
                logger.warning(f"No se pudo parsear el trap de {source_ip}, enviando raw")
                threading.Thread(
                    target=post_trap,
                    args=(source_ip, 'unknown', {}, data.hex()),
                    daemon=True,
                ).start()

        except Exception as e:
            logger.error(f"Error recibiendo UDP: {e}")


# ─── WAIT FOR API ─────────────────────────────────────────────────────────────
def wait_for_api():
    logger.info("Esperando que el API esté disponible...")
    for i in range(30):
        try:
            r = requests.get(f'{API_URL}/swagger.json', timeout=3)
            if r.status_code < 500:
                logger.info("API disponible. Iniciando listener.")
                return
        except Exception:
            pass
        logger.info(f"Reintento {i+1}/30...")
        time.sleep(3)
    logger.warning("API no respondió, iniciando listener de todos modos.")


if __name__ == '__main__':
    wait_for_api()
    start_listener()
