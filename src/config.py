"""Configuration validation and loading from environment variables."""

from os import environ
from os.path import exists, join
from typing import Dict


class ConfigError(Exception):
    """Raised when configuration validation fails."""
    pass


def validate_and_load() -> Dict[str, str]:
    """
    Validate and load configuration from environment variables.

    Returns:
        Dictionary containing validated configuration values:
        - workspace: GitHub workspace path
        - from: Markdown file path (relative to workspace)
        - to: Confluence page ID
        - cloud: Confluence cloud URL or subdomain
        - user: Confluence username
        - token: Confluence API token

    Raises:
        ConfigError: If any required configuration is missing or invalid
    """
    # Validate workspace
    workspace = environ.get('GITHUB_WORKSPACE')
    if not workspace:
        raise ConfigError(
            'GITHUB_WORKSPACE not set. This action must run in a GitHub Actions environment.'
        )

    # Load required inputs
    config = {'workspace': workspace}
    required_inputs = ['from', 'to', 'cloud', 'user', 'token']

    for key in required_inputs:
        value = environ.get(f'INPUT_{key.upper()}')
        if not value:
            raise ConfigError(
                f"Missing value for '{key}'\n"
                f"Check the '{key}' input in your workflow file"
            )
        config[key] = value

    # Validate markdown file exists
    markdown_path = join(workspace, config['from'])
    if not exists(markdown_path):
        raise ConfigError(
            f"Markdown file not found: {config['from']}\n"
            f"Check the 'from' input in your workflow"
        )

    # Validate page ID is numeric
    try:
        int(config['to'])
    except ValueError:
        raise ConfigError(
            f"Invalid page ID: {config['to']}\n"
            f"The 'to' input must be a numeric Confluence page ID"
        )

    # Basic URL validation for cloud input
    cloud = config['cloud']
    if '://' in cloud:
        # Full URL validation
        if not (cloud.startswith('http://') or cloud.startswith('https://')):
            raise ConfigError(
                f"Invalid cloud URL: {cloud}\n"
                f"URL must start with http:// or https://"
            )
    else:
        # Subdomain validation - should not contain special characters
        if not cloud.replace('-', '').replace('_', '').isalnum():
            raise ConfigError(
                f"Invalid cloud subdomain: {cloud}\n"
                f"Subdomain should only contain alphanumeric characters, hyphens, or underscores"
            )

    return config
