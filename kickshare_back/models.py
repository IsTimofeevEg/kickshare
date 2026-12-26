import pgserver
import psycopg

db = pgserver.get_server("./pgdata")
uri = db.get_uri()
print("Connection URI:", uri)

with psycopg.connect(uri) as conn:
    with conn.cursor() as cur:
        # 1. users
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            SERIAL PRIMARY KEY,
                phone_number  VARCHAR(15)  NOT NULL UNIQUE,
                email         VARCHAR(60)  NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                name          VARCHAR(25)  NOT NULL,
                lastname      VARCHAR(35)  NOT NULL,
                birth_date    DATE         NOT NULL,
                status        VARCHAR(20)  NOT NULL DEFAULT 'active'
                              CHECK (status IN ('active', 'blocked', 'deleted')),
                balance       NUMERIC(12,2) NOT NULL DEFAULT 0.00,
                created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. scooters
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scooters (
                id            SERIAL PRIMARY KEY,
                serial_number VARCHAR(30) NOT NULL UNIQUE,
                model         VARCHAR(30) NOT NULL,
                status        VARCHAR(20) NOT NULL DEFAULT 'available'
                              CHECK (status IN ('available', 'rented', 'maintenance', 'retired')),
                lat           NUMERIC(9,6)  NOT NULL,
                lon           NUMERIC(10,6) NOT NULL,
                battery       NUMERIC(5,2)  NOT NULL CHECK (battery BETWEEN 0 AND 100),
                created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 3. parking_zone
        cur.execute("""
            CREATE TABLE IF NOT EXISTS parking_zone (
                id             SERIAL PRIMARY KEY,
                name           VARCHAR(30) NOT NULL UNIQUE,
                zone_type      VARCHAR(30) NOT NULL
                               CHECK (zone_type IN ('allowed', 'forbidden')),
                min_lat        NUMERIC(9,6)  NOT NULL,
                min_lon        NUMERIC(10,6) NOT NULL,
                max_lat        NUMERIC(9,6)  NOT NULL,
                max_lon        NUMERIC(10,6) NOT NULL,
                penalty_amount NUMERIC(12,2) NOT NULL,
                is_active      BOOLEAN NOT NULL DEFAULT TRUE,
                CHECK (min_lat < max_lat),
                CHECK (min_lon < max_lon)
            )
        """)

        # 4. tariffs
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tariffs (
                id             SERIAL PRIMARY KEY,
                name           VARCHAR(25) NOT NULL,
                price_of_start NUMERIC(12,2) NOT NULL,
                price_for_min  NUMERIC(12,2) NOT NULL,
                fine           NUMERIC(12,2) NOT NULL,
                is_active      BOOLEAN NOT NULL DEFAULT TRUE
            )
        """)

        # 5. promo_code
        cur.execute("""
            CREATE TABLE IF NOT EXISTS promo_code (
                id             SERIAL PRIMARY KEY,
                code           VARCHAR(30) NOT NULL UNIQUE,
                discount_type  VARCHAR(30) NOT NULL
                               CHECK (discount_type IN ('percent', 'fixed')),
                discount_value NUMERIC(12,2) NOT NULL,
                valid_from     DATE NOT NULL,
                valid_until    DATE NOT NULL,
                max_users      INTEGER NOT NULL CHECK (max_users > 0),
                is_active      BOOLEAN NOT NULL DEFAULT TRUE,
                CHECK (valid_from < valid_until),
                CHECK (
                    (discount_type = 'percent' AND discount_value BETWEEN 1 AND 100)
                    OR (discount_type = 'fixed' AND discount_value > 0)
                )
            )
        """)

        # 6. rides
        cur.execute("""
            CREATE TABLE IF NOT EXISTS rides (
                id             SERIAL PRIMARY KEY,
                user_id        INTEGER NOT NULL REFERENCES users(id),
                scooter_id     INTEGER NOT NULL REFERENCES scooters(id),
                tariff_id      INTEGER NOT NULL REFERENCES tariffs(id),
                start_time     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                finish_time    TIMESTAMP,
                start_lat      NUMERIC(9,6)  NOT NULL,
                start_lon      NUMERIC(10,6) NOT NULL,
                finish_lat     NUMERIC(9,6),
                finish_lon     NUMERIC(10,6),
                duration_min   NUMERIC(8,2),
                cost           NUMERIC(12,2),
                status         VARCHAR(20) NOT NULL DEFAULT 'active'
                               CHECK (status IN ('active', 'finished', 'cancelled'))
            )
        """)

        # 7. payment
        cur.execute("""
            CREATE TABLE IF NOT EXISTS payment (
                id             SERIAL PRIMARY KEY,
                user_id        INTEGER NOT NULL REFERENCES users(id),
                ride_id        INTEGER REFERENCES rides(id),
                amount         NUMERIC(12,2) NOT NULL,
                type           VARCHAR(20) NOT NULL
                               CHECK (type IN ('topup', 'ride_payment', 'penalty')),
                status         VARCHAR(20) NOT NULL
                               CHECK (status IN ('finished', 'cancelled', 'await')),
                created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 8. promo_code_usages
        cur.execute("""
            CREATE TABLE IF NOT EXISTS promo_code_usages (
                id        SERIAL PRIMARY KEY,
                promo_id  INTEGER NOT NULL REFERENCES promo_code(id),
                user_id   INTEGER NOT NULL REFERENCES users(id),
                ride_id   INTEGER NOT NULL REFERENCES rides(id),
                used_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (promo_id, user_id)
            )
        """)

        print("All tables created successfully")