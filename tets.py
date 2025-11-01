To connect a third-party database (e.g., MySQL, PostgreSQL, or even NoSQL databases like MongoDB) to a Django project and maintain a persistent connection to execute queries, you will typically follow a few key steps. Here's how you can establish a persistent connection with a third-party database in Django:

### 1. Install the Required Database Driver

First, you need to install the appropriate database adapter for your third-party database.

* **For MySQL**:

  ```bash
  pip install mysqlclient
  ```

  Or for modern MySQL:

  ```bash
  pip install pymysql
  ```

* **For PostgreSQL**:

  ```bash
  pip install psycopg2
  ```

* **For MongoDB**:
  You can use `django-mongodb-engine` or `mongoengine` for MongoDB:

  ```bash
  pip install mongoengine
  ```

Make sure you install the correct one depending on which database you're using.

### 2. Configure Database Connection in `settings.py`

In Django, you can configure multiple databases in your `settings.py` file. To connect to a third-party database, you would typically update the `DATABASES` dictionary or create a custom database connection.

#### Example for MySQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',  # The backend you're using, like 'mysql', 'postgresql', etc.
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'your_db_host',  # Usually localhost or an IP address
        'PORT': 'your_db_port',  # Default MySQL port is 3306
    },
    'third_party_db': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'third_party_db_name',
        'USER': 'third_party_user',
        'PASSWORD': 'third_party_password',
        'HOST': 'third_party_host',
        'PORT': '3306',
    }
}
```

If you're connecting to MongoDB, the configuration would be different. You'll configure it using `mongoengine` or `django-mongodb-engine` depending on the package you're using.

### 3. Set Up Persistent Connections (Keep Connection Alive)

Django, by default, uses persistent connections to the database. However, depending on your database configuration and environment, you might need to tweak the settings to ensure persistence.

* **MySQL/ PostgreSQL**: Django uses persistent connections to the database by default unless the `CONN_MAX_AGE` setting is set to `0` (which would close connections after every request).

In `settings.py`:

```python
# This setting keeps the database connection alive for the specified number of seconds
DATABASES['default']['CONN_MAX_AGE'] = 60  # Persistent connection for 60 seconds
DATABASES['third_party_db']['CONN_MAX_AGE'] = 60  # Set persistent connection for third-party db as well
```

You can set this to `None` for unlimited persistence:

```python
DATABASES['default']['CONN_MAX_AGE'] = None  # Keep connection open indefinitely
```

* **MongoDB**: MongoDB doesn’t require connection pooling in the same way, but it is a good practice to use the `pool_size` parameter when configuring connections.

```python
import mongoengine
mongoengine.connect('third_party_db', host='mongodb://third_party_user:third_party_password@third_party_host/db_name', maxPoolSize=50)
```

### 4. Using Custom Database Connections (Optional)

If you're not using Django’s ORM (for example, for custom queries or non-relational databases), you can directly use Python’s database connectors (e.g., `mysqlclient`, `psycopg2`).

#### Example for MySQL:

```python
import MySQLdb

def get_custom_query_result():
    connection = MySQLdb.connect(
        user='third_party_user', 
        passwd='third_party_password',
        host='third_party_host',
        db='third_party_db_name'
    )
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM some_table")
    result = cursor.fetchall()
    connection.close()
    return result
```

### 5. Database Routers (Optional for Multiple Databases)

If you want to direct specific queries to the third-party database, you can set up **database routers** to manage multiple databases.

In `settings.py`:

```python
DATABASE_ROUTERS = ['myapp.routers.ThirdPartyDatabaseRouter']
```

Create a `routers.py` in your app:

```python
class ThirdPartyDatabaseRouter:
    def db_for_read(self, model, **hints):
        # Direct read queries for certain models to the third-party database
        if model._meta.app_label == 'myapp' and model._meta.db_table == 'third_party_table':
            return 'third_party_db'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.app_label == 'myapp' and model._meta.db_table == 'third_party_table':
            return 'third_party_db'
        return 'default'
```

### 6. Use the Connection for Queries

Once the setup is complete, you can use Django’s ORM to query data from your connected third-party database. If the database is configured as a `default` database, you can simply use models as usual. Otherwise, you would have to explicitly refer to the database you want to query.

For querying the third-party database, assuming you're using custom queries:

```python
# Example using Django ORM for a custom database (if needed):
from myapp.models import YourModel

# Read from the third-party database
data = YourModel.objects.using('third_party_db').all()
```

Or, if you're directly using a connection:

```python
from django.db import connections

def custom_query():
    with connections['third_party_db'].cursor() as cursor:
        cursor.execute("SELECT * FROM some_table")
        result = cursor.fetchall()
    return result
```

### Summary:

1. Install the necessary database driver.
2. Configure the connection in `settings.py`.
3. Adjust `CONN_MAX_AGE` for persistent connections.
4. Optionally set up **database routers** if you're working with multiple databases.
5. Use Django ORM or direct database connectors to interact with your third-party database.

Would you like to dive into a specific database type or more details on something?
