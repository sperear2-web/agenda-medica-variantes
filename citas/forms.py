from django import forms

from core.features import is_feature_enabled

from .models import Cita, Especialista


class CitaForm(forms.ModelForm):
    class Meta:
        model = Cita
        fields = ["paciente", "especialista", "fecha", "hora", "motivo"]
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
            "hora": forms.TimeInput(attrs={"type": "time", "step": 900}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if is_feature_enabled("multi_especialistas"):
            self.fields["especialista"].queryset = Especialista.objects.filter(activo=True)
        else:
            # Variante sin múltiples especialistas: se asigna el especialista principal.
            del self.fields["especialista"]
            principal = Especialista.obtener_principal()
            if principal is not None:
                self.instance.especialista = principal

    def clean(self):
        datos = super().clean()
        if "especialista" not in self.fields and self.instance.especialista_id is None:
            raise forms.ValidationError("No hay un especialista configurado para el consultorio.")
        return datos
