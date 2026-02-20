# Changelog

All notable changes to this project will be documented in this file.

## [2.0.0] - 2026-02-20

### Major Refactoring - Production Ready

**Breaking Changes:**
- Migrated from Pipenv to requirements.txt (simpler dependency management)
- Python 3.10 → 3.12

**Added:**
- ✅ Comprehensive error handling for all API operations
- ✅ Structured logging with INFO/ERROR levels
- ✅ Type hints throughout codebase
- ✅ Detailed error messages with troubleshooting guidance
- ✅ Input validation for all configuration values
- ✅ Modular code structure (5 focused modules)
- ✅ Support for HTTP status codes: 401, 403, 404, 409, 429, 500+
- ✅ Network error handling (timeouts, connection failures)
- ✅ Response validation for API calls
- ✅ Troubleshooting section in README

**Changed:**
- Refactored main.py from monolithic to modular architecture
- Improved logging output for GitHub Actions
- Updated Docker image to Python 3.12-alpine
- Enhanced README with better documentation and examples

**Technical Improvements:**
- `src/logger.py` - Structured logging setup
- `src/config.py` - Configuration validation with clear error messages
- `src/confluence.py` - Robust API client with comprehensive error handling
- `src/converter.py` - Clean markdown to HTML conversion
- `src/main.py` - Simplified orchestration layer

## [1.x] - 2020-2023

Legacy versions by [Niccolo Borgioli](https://github.com/cupcakearmy)

- Basic markdown to Confluence sync functionality
- Support for Atlassian Cloud and self-hosted instances
- GitHub Flavored Markdown extensions
