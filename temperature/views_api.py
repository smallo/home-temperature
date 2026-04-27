from rest_framework import viewsets

from temperature.models import (
    Configuration,
    Temperature,
    TemperatureDaily,
    TemperatureHourly,
    TemperatureMonthly,
)
from temperature.serializers import (
    ConfigurationSerializer,
    TemperatureDailySerializer,
    TemperatureHourlySerializer,
    TemperatureMonthlySerializer,
    TemperatureSerializer,
)
from temperature.services import set_mode, set_target_temperature


class TemperatureViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TemperatureSerializer

    def get_queryset(self):
        queryset = Temperature.objects.all()

        current_param = self.request.query_params.get("current", None)
        if current_param == "true":
            return queryset.order_by("-timestamp")[:1]

        from_param = self.request.query_params.get("from", None)
        to_param = self.request.query_params.get("to", None)
        if from_param is not None:
            queryset = queryset.filter(timestamp__gte=from_param)
        if to_param is not None:
            queryset = queryset.filter(timestamp__lte=to_param)
        return queryset


class TemperatureHourlyViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = "hour"
    serializer_class = TemperatureHourlySerializer

    def get_queryset(self):
        queryset = TemperatureHourly.objects.all()
        from_param = self.request.query_params.get("from", None)
        to_param = self.request.query_params.get("to", None)
        if from_param is not None:
            queryset = queryset.filter(hour__gte=from_param)
        if to_param is not None:
            queryset = queryset.filter(hour__lte=to_param)
        return queryset


class TemperatureDailyViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = "day"
    serializer_class = TemperatureDailySerializer

    def get_queryset(self):
        queryset = TemperatureDaily.objects.all()
        from_param = self.request.query_params.get("from", None)
        to_param = self.request.query_params.get("to", None)
        if from_param is not None:
            queryset = queryset.filter(day__gte=from_param)
        if to_param is not None:
            queryset = queryset.filter(day__lte=to_param)
        return queryset


class TemperatureMonthlyViewSet(viewsets.ReadOnlyModelViewSet):
    lookup_field = "month"
    serializer_class = TemperatureMonthlySerializer

    def get_queryset(self):
        queryset = TemperatureMonthly.objects.all()
        from_param = self.request.query_params.get("from", None)
        to_param = self.request.query_params.get("to", None)
        if from_param is not None:
            queryset = queryset.filter(month__gte=from_param)
        if to_param is not None:
            queryset = queryset.filter(month__lte=to_param)
        return queryset


class ConfigurationViewSet(viewsets.ModelViewSet):
    lookup_field = "key"
    serializer_class = ConfigurationSerializer
    queryset = Configuration.objects.all()

    def perform_update(self, serializer):
        key = serializer.validated_data.get("key") or self.get_object().key
        if key == Configuration.MODE:
            set_mode(serializer.validated_data["value"])
        elif key == Configuration.TARGET_TEMPERATURE:
            set_target_temperature(float(serializer.validated_data["value"]))
        elif key == Configuration.HEATER_STATUS:
            return

        serializer.save()
