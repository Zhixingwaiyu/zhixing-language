# 划词查询主服务
from typing import Dict, Optional, List
import bisect
import time
from ..utils.logger import get_logger
from .conjugation import ConjugationEngine
from .dictionary import DictionaryService
from .examples import ExampleGenerator
from .llm_client import get_llm_client
from ..config import Config

logger = get_logger(__name__)

# 用单例模式加载各模块
_conjugation_engine = None
_dictionary_service = None

def get_conjugation_engine():
    global _conjugation_engine
    if not _conjugation_engine:
        _conjugation_engine = ConjugationEngine()
    return _conjugation_engine

def get_dictionary_service():
    global _dictionary_service
    if not _dictionary_service:
        _dictionary_service = DictionaryService()
    return _dictionary_service

class WordLookupService:
    def __init__(self, sentences: List[Dict], language: str = 'spanish'):
        self.sentences = sentences
        self.language = language
        self.lang_map = Config.LANG_CODE_MAP
        
        self.conjugator = get_conjugation_engine()
        self.dictionary = get_dictionary_service()
        self.examples = ExampleGenerator(sentences, language)
        
        self._build_index()
        self._llm_call_log = {}
    
    def _get_lang_code(self, language: str) -> str:
        lang_lower = language.lower()
        code = self.lang_map.get(lang_lower)
        if code is None:
            logger.warning(f"未知语言代码: {language!r}，默认使用 'es'")
            return 'es'
        return code
    
    #建索引
    def _build_index(self):
        self.token_by_id = {}
        self.positions = []
        seen_ids = set()
        
        for sentence in self.sentences:
            for token in sentence.get('tokens', []):
                token_id = token.get('token_id')
                if not token_id or token_id in seen_ids:
                    continue
                    
                seen_ids.add(token_id)
                self.token_by_id[token_id] = {
                    'token': token,
                    'sentence': sentence.get('text', ''),
                    'sentence_id': sentence.get('sentence_id', '')
                }
                
                start = token.get('start_char')
                end = token.get('end_char')
                if start is not None and end is not None:
                    self.positions.append({
                        'start': start,
                        'end': end,
                        'token_id': token_id
                    })
        
        self.positions.sort(key=lambda x: x['start'])
    
    #根据位置找词
    def lookup_by_position(self, char_pos: int) -> Optional[Dict]:
        if not self.positions or char_pos is None:
            return None
        
        starts = [p['start'] for p in self.positions]
        idx = bisect.bisect_right(starts, char_pos) - 1
        
        if idx >= 0:
            pos_info = self.positions[idx]
            if pos_info['start'] <= char_pos < pos_info['end']:
                return self.token_by_id.get(pos_info['token_id'])
        
        return None
    
    def lookup_by_token_id(self, token_id: str) -> Optional[Dict]:
        return self.token_by_id.get(token_id)
    
    def get_basic_info(self, token_data: Dict) -> Dict:
        token = token_data.get('token', {})
        return {
            'word': token.get('text', ''),
            'lemma': token.get('lemma', token.get('text', '')),
            'pos': token.get('pos', ''),
            'morph': token.get('morph', ''),
            'sentence': token_data.get('sentence', '')
        }
    
    #返回本地数据
    def get_local_data(self, token_data: Dict) -> Dict:
        token = token_data.get('token', {})
        word = token.get('text', '')
        lemma = token.get('lemma', word)
        pos = token.get('pos', '')
        lang_code = self._get_lang_code(self.language)
        
        result = {
            'basic': self.get_basic_info(token_data),
            'definitions': self.dictionary.lookup_local_only(word, lang_code, lemma),
            'examples': self.examples.get_all_examples(token_data),
            'has_more': False
        }
        
        if pos == 'VERB':
            conj = self.conjugator.get_core_conjugations(lemma, self.language)
            if conj:
                result['conjugations'] = conj
        
        # 判断是否需要"更多"，只有用户点"更多"才调llm
        need_more = False
        if len(result['definitions']) < 2:
            need_more = True
        if len(result['examples']) < 2:
            need_more = True
        if pos == 'VERB' and 'conjugations' not in result:
            need_more = True
        
        result['has_more'] = need_more
        return result
    
    def get_llm_enhanced(self, token_data: Dict) -> Optional[Dict]:
        token = token_data.get('token', {})
        word = token.get('text', '')
        if not word:
            return None
        
        # 限流
        cache_key = f"{word}_{self.language}"
        current_time = time.time()
        
        calls = self._llm_call_log.get(cache_key, [])
        calls = [t for t in calls if current_time - t < 60]
        
        if len(calls) >= 2:
            return {'error': '请求太频繁，稍后再试', 'fallback': True}
        
        calls.append(current_time)
        self._llm_call_log[cache_key] = calls
        
        prompt = f"""
        单词：{word}
        语言：{self.language}
        上下文：{token_data.get('sentence', '')}
        词性：{token.get('pos', '')}
        
        请用中文提供：
        1. 这个词的意思
        2. 两个地道例句（带中文翻译）
        3. 常见搭配
        """
        
        try:
            client = get_llm_client()
            response = client.generate(prompt)
            return {'explanation': response, 'source': 'llm'}
        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            return {'error': '暂时无法获取深度解析', 'fallback': True}