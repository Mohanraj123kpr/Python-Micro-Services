#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
    SELECT 'CREATE DATABASE products_db'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'products_db')\gexec

    SELECT 'CREATE DATABASE orders_db'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'orders_db')\gexec

    SELECT 'CREATE DATABASE payments_db'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'payments_db')\gexec

    SELECT 'CREATE DATABASE notifications_db'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'notifications_db')\gexec
EOSQL
