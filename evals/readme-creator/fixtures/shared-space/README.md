# Hallbook

Hallbook is a solution for spaces. It runs on your own server and has a web interface.

![The week view with three bookings](assets/week.svg)

## Bookings

Someone asks for a time in a village hall. A keyholder approves it or suggests another time. Once approved, it appears in the public week view as confirmed.

## Run it

```sh
docker compose up -d
```

Open <http://localhost:8090> and create the first keyholder account.

## Limits

Hallbook doesn't take payments.
