\set ON_ERROR_STOP on
\getenv users_password USERS_DB_PASSWORD
\getenv courses_password COURSES_DB_PASSWORD
\getenv enrollments_password ENROLLMENTS_DB_PASSWORD

SELECT format('CREATE ROLE %I LOGIN', name)
FROM (VALUES ('learnhub_users'), ('learnhub_courses'), ('learnhub_enrollments')) AS roles(name)
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = name)
\gexec

ALTER ROLE learnhub_users PASSWORD :'users_password';
ALTER ROLE learnhub_courses PASSWORD :'courses_password';
ALTER ROLE learnhub_enrollments PASSWORD :'enrollments_password';

SELECT format('CREATE DATABASE %I OWNER %I', name, owner)
FROM (VALUES ('users_db', 'learnhub_users'), ('courses_db', 'learnhub_courses'),
             ('enrollment_db', 'learnhub_enrollments')) AS databases(name, owner)
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = name)
\gexec

REVOKE ALL ON DATABASE users_db FROM PUBLIC;
REVOKE ALL ON DATABASE courses_db FROM PUBLIC;
REVOKE ALL ON DATABASE enrollment_db FROM PUBLIC;
REVOKE CONNECT ON DATABASE postgres FROM PUBLIC;
REVOKE CONNECT ON DATABASE template1 FROM PUBLIC;
