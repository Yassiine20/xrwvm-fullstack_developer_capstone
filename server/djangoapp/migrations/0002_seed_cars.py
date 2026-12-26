from django.db import migrations
from djangoapp.populate import initiate


class Migration(migrations.Migration):
    dependencies = [("djangoapp", "0001_initial")]
    operations = [migrations.RunPython(initiate, migrations.RunPython.noop)]
