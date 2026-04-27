import datetime
import threading
import time

from django.core.management.base import BaseCommand

from temperature import services

next_call = time.time()


class Command(BaseCommand):
    help = "Takes a temperature sample every minute"

    def handle(self, *args, **options):
        global next_call
        self.stdout.write(str(datetime.datetime.now()))
        services.take_sample()

        next_call = next_call + 60
        threading.Timer(next_call - time.time(), lambda: self.handle(*args, **options)).start()
