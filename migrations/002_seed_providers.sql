-- PAYOS - Seed Payment Providers
-- Inserts default provider configurations for supported payment gateways

BEGIN;

INSERT INTO providers (id, name, display_name, type, status, config, supported_currencies, supported_countries, created_at, updated_at)
VALUES
    (
        'a1b2c3d4-e5f6-7890-abcd-ef1234567890',
        'stripe',
        'Stripe',
        'payment_gateway',
        'active',
        '{"api_version": "2024-01-01", "webhook_tolerance_seconds": 300}',
        ARRAY['USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'SGD', 'HKD', 'INR', 'BRL', 'MXN', 'CHF', 'SEK', 'NOK', 'DKK', 'NZD'],
        ARRAY['US', 'GB', 'CA', 'AU', 'JP', 'SG', 'HK', 'IN', 'BR', 'MX', 'DE', 'FR', 'IT', 'ES', 'NL', 'SE', 'NO', 'DK', 'NZ', 'CH'],
        NOW(),
        NOW()
    ),
    (
        'b2c3d4e5-f6a7-8901-bcde-f12345678901',
        'razorpay',
        'Razorpay',
        'payment_gateway',
        'active',
        '{"api_version": "v1", "webhook_secret_header": "X-Razorpay-Signature"}',
        ARRAY['INR', 'USD', 'EUR', 'GBP', 'SGD', 'AED', 'MYR'],
        ARRAY['IN', 'MY', 'SG'],
        NOW(),
        NOW()
    ),
    (
        'c3d4e5f6-a7b8-9012-cdef-123456789012',
        'cashfree',
        'Cashfree Payments',
        'payment_gateway',
        'active',
        '{"api_version": "2023-08-01", "environment": "production"}',
        ARRAY['INR'],
        ARRAY['IN'],
        NOW(),
        NOW()
    ),
    (
        'd4e5f6a7-b8c9-0123-defa-234567890123',
        'payu',
        'PayU',
        'payment_gateway',
        'active',
        '{"api_version": "v1", "salt_index": 1}',
        ARRAY['INR', 'USD', 'EUR', 'PLN', 'CZK', 'RON', 'HUF', 'BRL', 'ARS', 'COP'],
        ARRAY['IN', 'PL', 'CZ', 'RO', 'HU', 'BR', 'AR', 'CO', 'TR', 'ZA'],
        NOW(),
        NOW()
    ),
    (
        'e5f6a7b8-c9d0-1234-efab-345678901234',
        'adyen',
        'Adyen',
        'payment_gateway',
        'active',
        '{"api_version": "v71", "live_url_prefix": "", "hmac_key_header": "X-Adyen-Hmac"}',
        ARRAY['USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY', 'SGD', 'HKD', 'INR', 'BRL', 'MXN', 'CHF', 'SEK', 'NOK', 'DKK', 'NZD', 'ZAR', 'AED', 'SAR', 'KRW', 'TWD', 'THB', 'PHP', 'IDR', 'MYR', 'PLN', 'CZK', 'HUF', 'RON'],
        ARRAY['US', 'GB', 'CA', 'AU', 'JP', 'SG', 'HK', 'IN', 'BR', 'MX', 'DE', 'FR', 'IT', 'ES', 'NL', 'SE', 'NO', 'DK', 'NZ', 'ZA', 'AE', 'SA', 'KR', 'TW', 'TH', 'PH', 'ID', 'MY', 'PL', 'CZ', 'HU', 'RO'],
        NOW(),
        NOW()
    );

COMMIT;
