Home Temperature
================
Use a Raspberry Pi to read the temperature from a sensor, store it and show some graphs. Thermostat logic switches a boiler relay on or off so a target temperature can be maintained.

**Requirements:** Python 3.10+ (tested with Django 5.2 LTS).


Hardware
========

Electronics
-----------
### Temperature sensor circuit
![Temperature Sensor Circuit](./doc/diagrams/temperature-sensor.png "temperature sensor circuit diagram")

### Switch circuit
![Switch Circuit](./doc/diagrams/switch.png "switch circuit diagram")

Boxing
------
Coming soon


Software
========

Installation
------------

Install MySQL (production Pi):

```shell
sudo apt-get install mysql-server libmysqlclient-dev pkg-config python3-venv python3-pip
```

Create database and user:

```shell
sudo mysql -u root -p

CREATE DATABASE home_temperature CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'home'@'localhost' IDENTIFIED BY 'temperature';
GRANT ALL PRIVILEGES ON home_temperature.* TO 'home'@'localhost';
FLUSH PRIVILEGES;
```

Load 1-wire bus kernel modules:

```shell
sudo modprobe w1_gpio
sudo modprobe w1_therm
```

For loading the modules at boot time:

```shell
sudo vi /etc/modules
# add:
w1_gpio
w1_therm
```

```shell
sudo vi /boot/config.txt
# add:
dtoverlay=w1-gpio
```

Clone and install (Pi with MySQL):

```shell
git clone https://github.com/smallo/home-temperature
cd home-temperature

python3 -m venv ./tmp/venv/home-temperature
source ./tmp/venv/home-temperature/bin/activate
pip install -r requirements-rpi.txt
```

Apply migrations and load configuration + one sample temperature row:

```shell
python manage.py migrate
python manage.py loaddata temperature/fixtures/configuration.json
```

**Development on a laptop** (SQLite + mocked GPIO/sensor): install `requirements.txt` only, then:

```shell
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
DJANGO_SETTINGS_MODULE=home_temperature.settings_dev python manage.py migrate
DJANGO_SETTINGS_MODULE=home_temperature.settings_dev python manage.py loaddata temperature/fixtures/configuration.json
```


Executing
---------

*Production (Pi)* — GPIO usually requires root:

```shell
sudo su
./runserver.sh
./take_samples.sh
```

*Development* (SQLite + mocks):

```shell
python manage.py runserver --settings=home_temperature.settings_dev
```

Listen on all interfaces:

```shell
python manage.py runserver 0.0.0.0:8000 --settings=home_temperature.settings_dev
```


Boot scripts
------------
Init scripts under `scripts/` may need adapting for systemd on current Raspberry Pi OS.


URLs
----
 - http://localhost:8000/temperature
 - http://localhost:8000/admin
