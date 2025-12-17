"""Configuration loader for test smell detector."""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Default configuration
DEFAULT_CONFIG = {
    'assertion_roulette_threshold': 3,
    'long_test_threshold': 50,
    'duplication_similarity_threshold': 0.8,
    'log_level': 'INFO'
}


class ConfigLoader:
    """Loads and manages configuration."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize config loader.
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        config = DEFAULT_CONFIG.copy()
        
        if self.config_path:
            config_file = Path(self.config_path)
            
            if config_file.exists():
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        user_config = yaml.safe_load(f)
                    
                    if user_config:
                        # Merge user config with defaults
                        config.update(user_config)
                        logger.info(f"Loaded configuration from {config_file}")
                except Exception as e:
                    logger.warning(f"Error loading config file {config_file}: {e}")
                    logger.info("Using default configuration")
            else:
                logger.warning(f"Config file not found: {config_file}")
                logger.info("Using default configuration")
        else:
            # Try to load from default location
            default_paths = [
                Path.cwd() / 'config.yaml',
                Path(__file__).parent.parent.parent / 'config.yaml'
            ]
            
            for default_path in default_paths:
                if default_path.exists():
                    try:
                        with open(default_path, 'r', encoding='utf-8') as f:
                            user_config = yaml.safe_load(f)
                        
                        if user_config:
                            config.update(user_config)
                            logger.info(f"Loaded configuration from {default_path}")
                            break
                    except Exception as e:
                        logger.warning(f"Error loading config file {default_path}: {e}")
        
        return config

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration."""
        return self.config.copy()


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    loader = ConfigLoader(config_path)
    return loader.get_all()
