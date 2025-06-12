import yaml

def load_translations(filepath: str) -> dict:
    """Loads translations from a YAML file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: Translation file not found at {filepath}")
        return {}
    except yaml.YAMLError as e:
        print(f"Error parsing YAML file {filepath}: {e}")
        return {}

def get_string(key_path: str, language_code: str, translations_data: dict, default_lang: str = 'en') -> str:
    """
    Retrieves a translated string using a dot-separated key path.
    Falls back to default_lang if the translation for language_code is missing,
    then to the key_path itself if default_lang is also missing.
    """
    keys = key_path.split('.')
    current_level = translations_data
    try:
        for key in keys:
            current_level = current_level[key]
        
        translated_string = current_level.get(language_code)
        if translated_string is not None:
            return translated_string
        
        translated_string = current_level.get(default_lang)
        if translated_string is not None:
            return translated_string
        
        # Fallback to the first available language if the key exists but not for the specified or default lang
        if isinstance(current_level, dict) and current_level:
            return next(iter(current_level.values()))

    except (KeyError, TypeError): # Catches issues with navigating the dict or if current_level is not a dict
        pass 
    
    # Fallback to the key_path itself if no translation is found at all
    # This print can be helpful for debugging missing translations
    print(f"Warning: Translation not found for key '{key_path}' in language '{language_code}'. Falling back to key path.")
    return key_path