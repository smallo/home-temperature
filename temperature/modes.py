from datetime import datetime, time, timedelta

from temperature.models import Configuration


class On:
    @staticmethod
    def start():
        pass

    @staticmethod
    def is_on():
        return True


class Off:
    @staticmethod
    def start():
        pass

    @staticmethod
    def is_on():
        return False


class AutoSwitchOff:
    @staticmethod
    def start():
        current_datetime = datetime.now()
        current_time = current_datetime.time()
        auto_switch_off_time_str = Configuration.objects.filter(key=Configuration.MODE_SETTINGS_AUTO_SWITCH_OFF_TIME)[0].value
        auto_switch_off_time = time(
            int(auto_switch_off_time_str[0:2]),
            int(auto_switch_off_time_str[3:5]),
        )

        auto_switch_off_datetime = datetime.combine(current_datetime.date(), auto_switch_off_time)

        if current_time > auto_switch_off_time:
            auto_switch_off_datetime += timedelta(days=1)

        auto_switch_off_datetime_obj = Configuration.objects.filter(key=Configuration.MODE_SETTINGS_AUTO_SWITCH_OFF_DATETIME)[0]
        auto_switch_off_datetime_obj.value = auto_switch_off_datetime.strftime("%Y-%m-%dT%H:%MZ")
        auto_switch_off_datetime_obj.save()

        print("AutoSwitchOff mode started, it will switch off at: {}".format(auto_switch_off_datetime))

    @staticmethod
    def is_on():
        current_time = datetime.now()
        auto_switch_off_datetime_str = Configuration.objects.filter(key=Configuration.MODE_SETTINGS_AUTO_SWITCH_OFF_DATETIME)[0].value
        auto_switch_off_datetime = datetime.strptime(auto_switch_off_datetime_str, "%Y-%m-%dT%H:%MZ")

        on = current_time < auto_switch_off_datetime
        if not on:
            mode = Configuration.objects.filter(key=Configuration.MODE)[0]
            mode.value = Configuration.MODE_OFF
            mode.save()

        return on
