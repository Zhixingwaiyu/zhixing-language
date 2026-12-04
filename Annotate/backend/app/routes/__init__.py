from .files import bp as files_blueprint

try:
    from .tts import bp as tts_blueprint
except ImportError:
    tts_blueprint = None

__all__ = ["files_blueprint", "tts_blueprint"]
