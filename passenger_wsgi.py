import os
import sys

# Вказуємо шлях до папки з manage.py
sys.path.insert(0, '/home/aplotua/viknastyle.com.ua/rimini/windows_style/')

# Шлях до вашого віртуального оточення
INTERP = '/home/aplotua/viknastyle.com.ua/rimini/windows_style/venv/bin/python3'
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

os.environ['DJANGO_SETTINGS_MODULE'] = 'windows_style.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()