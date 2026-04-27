from django.conf import settings

from temperature.activators import ActivatorMock, ActivatorRpiGpio
from temperature.models import (
    Configuration,
    Temperature,
    TemperatureDaily,
    TemperatureHourly,
    TemperatureMonthly,
)
from temperature import modes
from temperature.readers import TempReaderDS18B20, TempReaderMock


if settings.USE_MOCK:
    _reader = TempReaderMock()
    _activator = ActivatorMock(int(settings.GPIO_HEATER_ACTIVATION_PIN))
else:
    _reader = TempReaderDS18B20()
    _activator = ActivatorRpiGpio(int(settings.GPIO_HEATER_ACTIVATION_PIN))


def set_mode(mode, do_activate=True):
    if mode not in (
        Configuration.MODE_ON,
        Configuration.MODE_OFF,
        Configuration.MODE_AUTO_SWITCH_OFF,
    ):
        raise ValueError("not supported mode")

    c = Configuration.objects.filter(key=Configuration.MODE)[0]
    c.value = mode
    c.save()

    class_mode = getattr(modes, mode)
    class_mode.start()

    if do_activate:
        activate_heater_if_necessary()


def set_target_temperature(target_temperature, do_activate=True):
    c = Configuration.objects.filter(key=Configuration.TARGET_TEMPERATURE)[0]
    c.value = target_temperature
    c.save()

    if do_activate:
        activate_heater_if_necessary()


def activate_heater_if_necessary():
    mode = Configuration.objects.filter(key=Configuration.MODE)[0].value
    print("Mode: {0}".format(mode))

    current_temperature_obj = Temperature.objects.all().order_by("-timestamp")[0]
    print(
        "Current temperature: {0}, measured at: {1}".format(
            current_temperature_obj.value,
            current_temperature_obj.timestamp,
        )
    )
    current_temperature = current_temperature_obj.value

    target_temperature = float(Configuration.objects.filter(key=Configuration.TARGET_TEMPERATURE)[0].value)
    print("Target temperature: {0}".format(target_temperature))

    hysteresis_threshold = float(Configuration.objects.filter(key=Configuration.HYSTERESIS_THRESHOLD)[0].value)
    print("Hysteresis threshold: {0}".format(hysteresis_threshold))

    heater_status_obj = Configuration.objects.filter(key=Configuration.HEATER_STATUS)[0]
    is_heater_on = Configuration.HEATER_ON == heater_status_obj.value
    print("Heater status: {0}".format(heater_status_obj.value))

    if is_heater_on:
        thermostat_on = current_temperature < (target_temperature + hysteresis_threshold)
    else:
        thermostat_on = current_temperature < (target_temperature - hysteresis_threshold)
    print("Is thermostat on?: {0}".format(thermostat_on))

    class_mode = getattr(modes, mode)
    is_on = class_mode.is_on()
    print("is On?: {0}".format(is_on))
    should_activate = thermostat_on and is_on
    print("Should heater be on?: {0}".format(should_activate))

    if should_activate and not is_heater_on:
        print("activating heater")
        _activator.activate()
        heater_status_obj.value = Configuration.HEATER_ON
        heater_status_obj.save()
    elif not should_activate and is_heater_on:
        print("deactivating heater")
        _activator.deactivate()
        heater_status_obj.value = Configuration.HEATER_OFF
        heater_status_obj.save()


def take_sample():
    temperature = _reader.get_temp()
    from datetime import datetime

    time = datetime.now()
    Temperature.objects.create(timestamp=time, value=temperature)

    activate_heater_if_necessary()

    hour = time.strftime("%Y%m%d%H")
    hour_obj = TemperatureHourly.objects.filter(hour=hour)
    if len(hour_obj) == 0:
        TemperatureHourly.objects.create(
            hour=hour,
            n_samples=1,
            sum_value=temperature,
            min_value=temperature,
            max_value=temperature,
        )
    else:
        hour_obj = hour_obj[0]
        hour_obj.n_samples += 1
        hour_obj.sum_value += temperature
        if temperature < hour_obj.min_value:
            hour_obj.min_value = temperature
        if temperature > hour_obj.max_value:
            hour_obj.max_value = temperature
        hour_obj.save()

    day = time.strftime("%Y%m%d")
    day_obj = TemperatureDaily.objects.filter(day=day)
    if len(day_obj) == 0:
        TemperatureDaily.objects.create(
            day=day,
            n_samples=1,
            sum_value=temperature,
            min_value=temperature,
            max_value=temperature,
        )
    else:
        day_obj = day_obj[0]
        day_obj.n_samples += 1
        day_obj.sum_value += temperature
        if temperature < day_obj.min_value:
            day_obj.min_value = temperature
        if temperature > day_obj.max_value:
            day_obj.max_value = temperature
        day_obj.save()

    month = time.strftime("%Y%m")
    month_obj = TemperatureMonthly.objects.filter(month=month)
    if len(month_obj) == 0:
        TemperatureMonthly.objects.create(
            month=month,
            n_samples=1,
            sum_value=temperature,
            min_value=temperature,
            max_value=temperature,
        )
    else:
        month_obj = month_obj[0]
        month_obj.n_samples += 1
        month_obj.sum_value += temperature
        if temperature < month_obj.min_value:
            month_obj.min_value = temperature
        if temperature > month_obj.max_value:
            month_obj.max_value = temperature
        month_obj.save()
