#!/usr/bin/env python
'''
Obsługa poleceń Django.

main przekazuje polecenie i jego argumenty do Django.
'''

import os
import sys


def main():
    '''
    Uruchamia polecenie z konfiguracją wskazaną przez DJANGO_SETTINGS_MODULE.

    Domyślnie korzysta z pokecardsfinder.settings.
    '''
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pokecardsfinder.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
