# QuerySet Performance: Application List

## 1. Objective

This document records the S08 QuerySet optimization exercise for the Job
Application Tracker project.

The goal was to reproduce the N+1 query problem when retrieving
applications and their related companies, then reduce the number of
database queries using Django's `select_related()`.

## 2. The N+1 problem

An application belongs to a company through a `ForeignKey`. When
applications are retrieved without loading their related companies,
accessing `application.company.name` inside a loop can cause Django to
execute an additional query for each application.

The unoptimized query function is:

``` python
from apps.applications.models import Application


def list_applications():
    """Return all applications without prefetching related objects (unoptimized)."""
    return Application.objects.all()
```

The query was evaluated by iterating over the applications and accessing
each related company:

``` python
applications = list_applications()

for application in applications:
    print(application.company.name)
```

## 3. Unoptimized query count

There were 35 application records in the test data.

The measured query count was:

  Query                                    Count
  ------------------------------------- --------
  Retrieve all applications                    1
  Retrieve each application's company         35
  **Total**                               **36**

The total is 36 queries: one query for the applications plus one
additional company query for each of the 35 applications.

## 4. Optimized implementation

The optimized function uses `select_related("company")`:

``` python
def list_applications_optimized():
    """Return all applications with their related company joined in a single SQL query."""
    return Application.objects.select_related("company")
```

The same access pattern was then used:

``` python
applications = list_applications_optimized()

for application in applications:
    print(application.company.name)
```

`select_related()` tells Django to retrieve the application rows and
their related company rows together using a SQL JOIN. The company data
is therefore available when each application is accessed, without an
additional query for every application.

## 5. Optimized query count

The measured query count was:

  Query                                                        Count
  ---------------------------------------------------------- -------
  Retrieve applications and related companies using a JOIN         1
  **Total**                                                    **1**

## 6. Before-and-after comparison

  -----------------------------------------------------------------------------------------------------
  Implementation                                                 Applications               SQL queries
  ------------------------------------------------- ------------------------- -------------------------
  `Application.objects.all()` followed by company                          35                        36
  access                                                                      

  `Application.objects.select_related("company")`                          35                         1
  followed by company access                                                  
  -----------------------------------------------------------------------------------------------------

The query count decreased from 36 to 1, a reduction of approximately
97.2%.

The optimized query count remains one as the number of application rows
increases, for this specific application-to-company access pattern. The
amount of data returned can still grow, so a constant query count does
not by itself guarantee constant response time or low memory use.

## 7. How the measurements were taken

Each measurement was isolated by resetting Django's query log before
evaluating a fresh QuerySet:

``` python
from django.db import connection, reset_queries

reset_queries()
applications = list_applications()

for application in applications:
    print(application.company.name)

print(len(connection.queries))
```

The same pattern was used for `list_applications_optimized()`.

The observed counts were:

-   Unoptimized: `36`
-   Optimized: `1`

`connection.queries` is useful for development-time inspection when
query logging is enabled (normally with `DEBUG=True`). The query log
must be reset before each independent measurement; otherwise, it
includes queries executed earlier in the shell session.

## 8. Key takeaway

Use `select_related()` when a query needs related objects through a
single-valued relationship such as a `ForeignKey` or `OneToOneField`. It
uses a SQL JOIN to avoid the N+1 pattern demonstrated here.

This exercise measures application retrieval with the related company.
It does not, by itself, prove that a future API list endpoint meets the
project's full query budget. Endpoint-level query counts should be
verified when the endpoint and its filtering and pagination behaviour
are implemented.
