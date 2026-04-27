from rest_framework import serializers

from temperature.models import (
    Configuration,
    Temperature,
    TemperatureDaily,
    TemperatureHourly,
    TemperatureMonthly,
)


class TemperatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Temperature
        fields = ("timestamp", "value")


class TemperatureHourlySerializer(serializers.ModelSerializer):
    class Meta:
        model = TemperatureHourly
        fields = ("hour", "n_samples", "sum_value", "min_value", "max_value")


class TemperatureDailySerializer(serializers.ModelSerializer):
    class Meta:
        model = TemperatureDaily
        fields = ("day", "n_samples", "sum_value", "min_value", "max_value")


class TemperatureMonthlySerializer(serializers.ModelSerializer):
    class Meta:
        model = TemperatureMonthly
        fields = ("month", "n_samples", "sum_value", "min_value", "max_value")


class ConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Configuration
        fields = ("key", "value")
