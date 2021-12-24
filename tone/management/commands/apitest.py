from django.core.management.base import BaseCommand
from django.core.servers.basehttp import get_internal_wsgi_application


class Command(BaseCommand):
    default_port = '8000'

    def add_arguments(self, parser):
        parser.add_argument(
            'addr_port', nargs='?',
            help='Optional port number, or ipaddr:port'
        )

    def execute(self, *args, **options):
        if not options['addr_port']:
            options['addr_port'] = self.default_port
        super().execute(*args, **options)

    def get_handler(self, *args, **options):
        """Return the default WSGI handler for the runner."""
        return get_internal_wsgi_application()

    def handle(self, *args, **options):
        pass
