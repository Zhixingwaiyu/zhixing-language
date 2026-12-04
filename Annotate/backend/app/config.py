import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 10 * 1024 * 1024))
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:////app/data/learn.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "*").split(",")
        if origin.strip()
    ]
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", "5000"))
    APP_DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"

    # 混元 API Key（必须通过环境变量设置）
    HUANYUAN_API_KEY = os.getenv("HUANYUAN_API_KEY", "")

    # ========== LLM 配置 ==========
    LLM_MODEL = "hunyuan-turbos-latest"
    LLM_BASE_URL = "https://api.hunyuan.cloud.tencent.com/v1"
    LLM_TIMEOUT = 300
    LLM_TEMPERATURE = 0.7

    # ========== FreeDict 词库配置 ==========
    # 词库文件存放目录（相对于项目根目录）
    DICT_PATH = os.getenv("DICT_PATH", "config/dictionaries")

    # 支持的语言列表
    SUPPORTED_LANGUAGES = {
        "en": "英语",
        "es": "西班牙语",
        "fr": "法语",
        "ru": "俄语",
    }

    # FreeDict 下载源（GitHub release）
    FREEDICT_SOURCES = {
        # 西班牙语-英语（spa-eng）转中文释义通过LLM补全
        "es": "https://github.com/freedict/fd-dictionaries/releases/download/2024-02-15/freedict-spa-eng.tei.tar.xz",
        "fr": "https://github.com/freedict/fd-dictionaries/releases/download/2024-02-15/freedict-fra-eng.tei.tar.xz",
        "ru": "https://github.com/freedict/fd-dictionaries/releases/download/2024-02-15/freedict-rus-eng.tei.tar.xz",
    }

    # ========== 语言规则配置 ==========（目前只有西语和法语，后续加语言只需要在这里面添加）
    # ========== 语言规则配置 ==========（目前只有西语和法语，后续加语言只需要在这里面添加）
    LANGUAGE_RULES = {
        # 变位规则
        "es": {
            "name": "西班牙语",
            "verb_endings": {
                "ar": {
                    "present": {
                        "yo": "o",
                        "tu": "as",
                        "el": "a",
                        "nosotros": "amos",
                        "vosotros": "áis",
                        "ellos": "an",
                    },
                    "past": {
                        "yo": "é",
                        "tu": "aste",
                        "el": "ó",
                        "nosotros": "amos",
                        "vosotros": "asteis",
                        "ellos": "aron",
                    },
                    "future": {
                        "yo": "aré",
                        "tu": "arás",
                        "el": "ará",
                        "nosotros": "aremos",
                        "vosotros": "aréis",
                        "ellos": "arán",
                    },
                },
                "er": {
                    "present": {
                        "yo": "o",
                        "tu": "es",
                        "el": "e",
                        "nosotros": "emos",
                        "vosotros": "éis",
                        "ellos": "en",
                    },
                    "past": {
                        "yo": "í",
                        "tu": "iste",
                        "el": "ió",
                        "nosotros": "imos",
                        "vosotros": "isteis",
                        "ellos": "ieron",
                    },
                    "future": {
                        "yo": "eré",
                        "tu": "erás",
                        "el": "erá",
                        "nosotros": "eremos",
                        "vosotros": "eréis",
                        "ellos": "erán",
                    },
                },
                "ir": {
                    "present": {
                        "yo": "o",
                        "tu": "es",
                        "el": "e",
                        "nosotros": "imos",
                        "vosotros": "ís",
                        "ellos": "en",
                    },
                    "past": {
                        "yo": "í",
                        "tu": "iste",
                        "el": "ió",
                        "nosotros": "imos",
                        "vosotros": "isteis",
                        "ellos": "ieron",
                    },
                    "future": {
                        "yo": "iré",
                        "tu": "irás",
                        "el": "irá",
                        "nosotros": "iremos",
                        "vosotros": "iréis",
                        "ellos": "irán",
                    },
                },
            },
            "irregular_verbs": {
                "ser": {
                    "present": {
                        "yo": "soy",
                        "tu": "eres",
                        "el": "es",
                        "nosotros": "somos",
                        "vosotros": "sois",
                        "ellos": "son",
                    },
                    "past": {
                        "yo": "fui",
                        "tu": "fuiste",
                        "el": "fue",
                        "nosotros": "fuimos",
                        "vosotros": "fuisteis",
                        "ellos": "fueron",
                    },
                },
                "ir": {
                    "present": {
                        "yo": "voy",
                        "tu": "vas",
                        "el": "va",
                        "nosotros": "vamos",
                        "vosotros": "vais",
                        "ellos": "van",
                    },
                    "past": {
                        "yo": "fui",
                        "tu": "fuiste",
                        "el": "fue",
                        "nosotros": "fuimos",
                        "vosotros": "fuisteis",
                        "ellos": "fueron",
                    },
                },
                "tener": {
                    "present": {
                        "yo": "tengo",
                        "tu": "tienes",
                        "el": "tiene",
                        "nosotros": "tenemos",
                        "vosotros": "tenéis",
                        "ellos": "tienen",
                    }
                },
            },
        },
        "fr": {
            "name": "法语",
            "verb_endings": {
                "er": {
                    "present": {
                        "je": "e",
                        "tu": "es",
                        "il": "e",
                        "nous": "ons",
                        "vous": "ez",
                        "ils": "ent",
                    }
                },
                "ir": {
                    "present": {
                        "je": "is",
                        "tu": "es",
                        "il": "it",
                        "nous": "issons",
                        "vous": "issez",
                        "ils": "issent",
                    }
                },
            },
            "irregular_verbs": {
                "être": {
                    "present": {
                        "je": "suis",
                        "tu": "es",
                        "il": "est",
                        "nous": "sommes",
                        "vous": "êtes",
                        "ils": "sont",
                    }
                },
                "avoir": {
                    "present": {
                        "je": "ai",
                        "tu": "as",
                        "il": "a",
                        "nous": "avons",
                        "vous": "avez",
                        "ils": "ont",
                    }
                },
            },
        },
    }

    # ========== 例句模板 ==========
    EXAMPLE_TEMPLATES = {
        "es": {
            "VERB": [
                "Yo {word} todos los días.",
                "Ella {word} muy bien.",
                "¿Tú {word} a menudo?",
                "Nosotros {word} en casa.",
            ],
            "NOUN": [
                "El {word} es importante.",
                "Necesito un {word} nuevo.",
                "¿Dónde está el {word}?",
                "Me gusta este {word}.",
            ],
            "ADJ": [
                "Es un hombre {word}.",
                "La casa es {word}.",
                "Este libro es muy {word}.",
            ],
            "DEFAULT": ["Esto es {word}.", "Mira este {word}."],
        },
        "fr": {
            "VERB": [
                "Je {word} tous les jours.",
                "Elle {word} très bien.",
                "Nous {word} ensemble.",
            ],
            "NOUN": [
                "Le {word} est important.",
                "Où est le {word}?",
                "J'aime ce {word}.",
            ],
            "DEFAULT": ["C'est {word}.", "Voici {word}."],
        },
    }

    # ========== 语言代码映射 ==========
    LANG_CODE_MAP = {
        "english": "en",
        "英语": "en",
        "en": "en",
        "spanish": "es",
        "español": "es",
        "es": "es",
        "french": "fr",
        "français": "fr",
        "fr": "fr",
        "russian": "ru",
        "русский": "ru",
        "ru": "ru",
        "german": "de",
        "deutsch": "de",
        "de": "de",
        "italian": "it",
        "italiano": "it",
        "it": "it",
    }
