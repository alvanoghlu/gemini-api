# Error Log — Day 37

## Test 1: Invalid API Key

- Error class: ClientError
- HTTP status: 400
- Reason: API_KEY_INVALID
- Type: Permanent error
- Retry: No

## Test 2: Internet Connection Disabled

- Error class: ConnectError
- Message: getaddrinfo failed
- Type: Temporary error
- Retry: Yes

## Timeout Configuration

- Timeout: 30 seconds
- SDK automatic retries: Disabled
- Retry attempts: 1