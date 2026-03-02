from django.db import models
from django.contrib.auth.models import User
from apps.olts.infrastructure.models.olt_model import OltModel
from apps.traps.infrastructure.models.trap_model import TrapModel


class AlarmModel(models.Model):
    STATUS_CHOICES = [
        ('active', 'Activa'),
        ('acknowledged', 'Reconocida'),
        ('resolved', 'Resuelta'),
    ]
    SEVERITY_CHOICES = [
        ('critical', 'Crítica'),
        ('major', 'Mayor'),
        ('minor', 'Menor'),
        ('warning', 'Advertencia'),
        ('informational', 'Informativa'),
    ]

    olt = models.ForeignKey(
        OltModel, on_delete=models.CASCADE, related_name='alarms', verbose_name="OLT"
    )
    trap = models.ForeignKey(
        TrapModel, on_delete=models.SET_NULL, null=True, related_name='alarms', verbose_name="Trap origen"
    )
    title = models.CharField(max_length=300, verbose_name="Título")
    description = models.TextField(verbose_name="Descripción")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, verbose_name="Severidad")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Estado")
    source_ip = models.GenericIPAddressField(verbose_name="IP Origen")
    trap_oid = models.CharField(max_length=500, verbose_name="OID del Trap")
    raised_at = models.DateTimeField(auto_now_add=True, verbose_name="Levantada en")
    acknowledged_at = models.DateTimeField(null=True, blank=True, verbose_name="Reconocida en")
    acknowledged_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='acknowledged_alarms', verbose_name="Reconocida por"
    )
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name="Resuelta en")
    resolved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='resolved_alarms', verbose_name="Resuelta por"
    )
    notes = models.TextField(null=True, blank=True, verbose_name="Notas")

    class Meta:
        db_table = 'alarms'
        verbose_name = 'Alarma'
        verbose_name_plural = 'Alarmas'
        ordering = ['-raised_at']
        indexes = [
            models.Index(fields=['status', 'severity']),
            models.Index(fields=['olt', 'status']),
            models.Index(fields=['trap_oid', 'status']),
        ]

    def __str__(self):
        return f"[{self.severity.upper()}] {self.title} - {self.status}"
