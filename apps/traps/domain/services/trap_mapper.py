"""
Servicio de dominio: mapea OIDs SNMP a tipos de trap legibles y severidad.
Aquí se centraliza el conocimiento de qué OID significa qué en las OLTs.
Amplía este diccionario con los OIDs específicos de tu fabricante (Huawei, ZTE, Nokia, etc.)
"""
from apps.traps.domain.entities.trap import TrapSeverity

# Formato: {oid_prefix: (trap_type_name, severity)}
OID_MAP: dict = {
    # --- Estándar SNMP RFC 1215 ---
    "1.3.6.1.6.3.1.1.5.1": ("coldStart", TrapSeverity.WARNING),
    "1.3.6.1.6.3.1.1.5.2": ("warmStart", TrapSeverity.INFORMATIONAL),
    "1.3.6.1.6.3.1.1.5.3": ("linkDown", TrapSeverity.CRITICAL),
    "1.3.6.1.6.3.1.1.5.4": ("linkUp", TrapSeverity.CLEARED),
    "1.3.6.1.6.3.1.1.5.5": ("authenticationFailure", TrapSeverity.MAJOR),
    "1.3.6.1.6.3.1.1.5.6": ("egpNeighborLoss", TrapSeverity.MAJOR),

    # =========================================================
    # Huawei OLT – ampliación (fibra / PON / energía / seguridad)
    # =========================================================
    "1.3.6.1.4.1.2011.6.6.1.3.3": ("hwOnuLofAlarm", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.2011.6.6.1.3.4": ("hwOnuLofAlarmClear", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.3.5": ("hwOnuOpticalPowerLow", TrapSeverity.WARNING),
    "1.3.6.1.4.1.2011.6.6.1.3.6": ("hwOnuOpticalPowerLowClear", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.3.7": ("hwOnuOpticalPowerHigh", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.2011.6.6.1.3.8": ("hwOnuOpticalPowerHighClear", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.6.1": ("hwPonPortDown", TrapSeverity.CRITICAL),
    "1.3.6.1.4.1.2011.6.6.1.6.2": ("hwPonPortUp", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.6.3": ("hwPonPortCongestion", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.2011.6.6.1.6.4": ("hwPonPortCongestionClear", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.7.1": ("hwPowerSupplyFailure", TrapSeverity.CRITICAL),
    "1.3.6.1.4.1.2011.6.6.1.7.2": ("hwPowerSupplyRestore", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.7.3": ("hwFanFailure", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.2011.6.6.1.7.4": ("hwFanRestore", TrapSeverity.CLEARED),

    "1.3.6.1.4.1.2011.6.6.1.8.1": ("hwOnuAuthFail", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.2011.6.6.1.8.2": ("hwOnuIllegal", TrapSeverity.CRITICAL),
    "1.3.6.1.4.1.2011.6.6.1.8.3": ("hwOnuMacConflict", TrapSeverity.MAJOR),
    

    # --- ZTE OLT (C300 / C320) ---
    "1.3.6.1.4.1.3902.1015.1.1.1":  ("zteOnuOffline", TrapSeverity.MAJOR),
    "1.3.6.1.4.1.3902.1015.1.1.2":  ("zteOnuOnline", TrapSeverity.CLEARED),
    "1.3.6.1.4.1.3902.1015.2.1.1":  ("ztePonPortDown", TrapSeverity.CRITICAL),
    "1.3.6.1.4.1.3902.1015.2.1.2":  ("ztePonPortUp", TrapSeverity.CLEARED),
    "1.3.6.1.4.1.3902.1015.3.1.1":  ("zteSignalLow", TrapSeverity.WARNING),
    "1.3.6.1.4.1.3902.1015.3.1.2":  ("zteSignalCritical", TrapSeverity.CRITICAL),
}

# OIDs que representan "limpieza" de alarma (para auto-resolver alarmas activas)
CLEARING_OIDS = {oid for oid, (_, sev) in OID_MAP.items() if sev == TrapSeverity.CLEARED}


def resolve_trap_type(oid: str) -> tuple[str, TrapSeverity]:
    """
    Retorna (trap_type_name, severity) para el OID dado.
    Busca coincidencia exacta primero, luego por prefijo.
    """
    if oid in OID_MAP:
        return OID_MAP[oid]

    # Búsqueda por prefijo (OIDs con índice al final)
    for key, value in OID_MAP.items():
        if oid.startswith(key):
            return value

    return ("unknownTrap", TrapSeverity.WARNING)


def is_clearing_trap(oid: str) -> bool:
    """Indica si el trap limpia/resuelve una alarma existente."""
    if oid in CLEARING_OIDS:
        return True
    return any(oid.startswith(clearing_oid) for clearing_oid in CLEARING_OIDS)


def humanize_trap_type(name: str) -> str:
    """Convierte un identificador técnico de trap en texto legible.

    Ejemplos:
      hwBoardFailure -> "hw Board Failure"  (se pueden pulir más adelante)
      zteOnuOffline -> "zte Onu Offline"
    """
    import re
    # insertar espacio antes de mayúsculas, reemplazar guiones bajos
    s = re.sub(r'(?<!^)(?=[A-Z])', ' ', name)
    return s.replace('_', ' ')


def humanize_varbinds(varbinds: dict) -> str:
    """Convierte un diccionario de varbinds en cadena legible.

    Ordena por clave para estabilidad. Si no hay varbinds retorna "sin datos".
    """
    if not varbinds:
        return "sin datos"
    parts = []
    for k in sorted(varbinds.keys()):
        parts.append(f"{k}={varbinds[k]}")
    return "; ".join(parts)



# mapa de OIDs de varbind a etiquetas humanas semánticas
VARBIND_META_MAP = {
    # ejemplos de OIDs de prueba; reemplace por los reales según proveedor
    '1.3.6.1.4.1.9999.1': 'Cliente',
    '1.3.6.1.4.1.9999.2': 'Estado',
    '1.3.6.1.4.1.9999.3': 'Causa',
    '1.3.6.1.4.1.9999.4': 'Impacto',
    '1.3.6.1.4.1.9999.5': 'Última medición',
    '1.3.6.1.4.1.9999.6': 'Acción recomendada',
    '1.3.6.1.4.1.9999.7': 'Número de afectados',
    '1.3.6.1.4.1.9999.8': 'Incidente asociado',
}

def extract_alarm_meta(oid: str, varbinds: dict) -> dict:
    """Intenta derivar información útil del trap para enriquecer la alarma.

    Busca campos conocidos dentro de los varbinds y devuelve un diccionario con
    claves humanas (Cliente, Estado, Causa, Impacto, Última medición, etc.).
    Utiliza VARBIND_META_MAP para traducir OIDs concretos y caídas heurísticas
    cuando sólo se dispone de nombres genéricos.
    """
    meta: dict = {}
    for k, v in varbinds.items():
        key = str(k)
        val = str(v)
        # traducción explícita por OID
        if key in VARBIND_META_MAP:
            meta[VARBIND_META_MAP[key]] = val
            continue

        kl = key.lower()
        if 'client' in kl or 'cliente' in kl:
            meta['Cliente'] = val
        if 'service' in kl and 'status' in kl:
            meta['Estado'] = val
        if 'cause' in kl or 'causa' in kl:
            meta['Causa'] = val
        if 'incident' in kl:
            meta['Incidente asociado'] = 'Sí' if val and val not in ('0', 'false') else 'No'
        if 'impact' in kl or 'afect' in kl:
            meta['Impacto'] = val
        if 'optical' in kl or 'signal' in kl:
            # incluir unidad si parece un valor numérico
            try:
                num = float(val)
                meta['Última medición'] = f"{num} dBm"
            except Exception:
                meta['Última medición'] = val
        if 'action' in kl or 'recommend' in kl or 'accion' in kl:
            meta['Acción recomendada'] = val
        if 'onu' in kl and any(ch.isdigit() for ch in val):
            meta['Número de afectados'] = val
    return meta
