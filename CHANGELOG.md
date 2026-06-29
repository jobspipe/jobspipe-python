# Changelog

All notable changes to this project are documented here. This project adheres
to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-06-29

Initial release.

- Synchronous `Jobspipe` and asynchronous `AsyncJobspipe` clients.
- `client.jobs.search(...)` and auto-paginating `client.jobs.iter(...)`.
- `client.stack.scan(...)` for website tech-stack detection.
- Fully typed pydantic response models; ships `py.typed`.
- Automatic retries with exponential backoff and `Retry-After` support.
- Typed exception hierarchy (`AuthenticationError`, `RateLimitError`, ...).
