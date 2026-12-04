# 变位规则引擎
from typing import Dict, Optional
from ..utils.logger import get_logger
from ..config import Config

logger = get_logger(__name__)

class ConjugationEngine:
    def __init__(self):
        # 直接从 Config 读取规则
        self.rules = Config.LANGUAGE_RULES
        self.lang_map = Config.LANG_CODE_MAP
    
    def _get_lang_code(self, language: str) -> str:
        """语言名转代码"""
        lang_lower = language.lower()
        lang_code = self.lang_map.get(lang_lower)
        
        if not lang_code:
            logger.warning(f"未知语言: {language}，用西班牙语兜底")
            return 'es'
        
        return lang_code
    
    def get_core_conjugations(self, verb: str, language: str) -> Dict:
        """获取五个核心时态的变位"""
        if not verb or not isinstance(verb, str):
            return {}
        
        verb = verb.lower().strip()
        lang_code = self._get_lang_code(language)
        lang_rules = self.rules.get(lang_code, {})
        
        if not lang_rules:
            return {}
        
        # 先查不规则动词
        irregulars = lang_rules.get('irregular_verbs', {})
        if verb in irregulars:
            return irregulars[verb]
        
        # 规则动词处理
        endings = lang_rules.get('verb_endings', {})
        if not endings:
            return {}
        
        verb_type = None
        for ending in endings.keys():
            if verb.endswith(ending):
                verb_type = ending
                break
        
        if not verb_type:
            return {}
        
        stem = verb[:-len(verb_type)]
        tense_rules = endings[verb_type]
        
        result = {}
        for tense, persons in tense_rules.items():
            conjugations = {}
            for person, suffix in persons.items():
                conjugations[person] = stem + suffix
            result[tense] = conjugations
        
        return result