from django.db import models
from django.contrib.auth.models import User


class OltModel(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    ip_address = models.GenericIPAddressField(unique=True, verbose_name="Dirección IP")
    password = models.CharField(max_length=255, verbose_name="Contraseña")
    snmp_port = models.PositiveIntegerField(default=161, verbose_name="Puerto SNMP")
    ssh_port = models.PositiveIntegerField(default=22, verbose_name="Puerto SSH")
    is_active = models.BooleanField(default=True, verbose_name="Estado")
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de registro")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='olts', verbose_name="Creado por"
    )

    class Meta:
        db_table = 'olts'
        verbose_name = 'OLT'
        verbose_name_plural = 'OLTs'
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.name} ({self.ip_address})"
