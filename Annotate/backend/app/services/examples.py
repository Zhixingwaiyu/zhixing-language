# 例句生成器，优先用原文
import random
import hashlib
from typing import List, Dict, Optional
from ..config import Config

class ExampleGenerator:
    def __init__(self, sentences: List[Dict], language: str):
        self.sentences = sentences
        self.language = language
        self.lang_map = Config.LANG_CODE_MAP
        self.templates = Config.EXAMPLE_TEMPLATES
        
        # 设置随机种子
        self._seed_from_sentences(sentences)
    
    def _get_lang_code(self, language: str) -> str:
        lang_lower = language.lower()
        return self.lang_map.get(lang_lower, 'es')
    
    def _seed_from_sentences(self, sentences):
        if sentences:
            text = ''.join([s.get('text', '') for s in sentences[:5]])
            seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % 10000
            random.seed(seed)
    
    def get_context_example(self, token_data: Dict) -> Optional[Dict]:
        target_sentence = token_data.get('sentence', '')
        if not target_sentence:
            return None
        
        return {
            'text': target_sentence,
            'source': '原文',
            'type': 'context'
        }
    
    def get_template_example(self, word: str, pos: str) -> Optional[Dict]:
        if not word:
            return None
        
        lang_code = self._get_lang_code(self.language)
        lang_templates = self.templates.get(lang_code, self.templates.get('es', {}))
        pos_templates = lang_templates.get(pos, lang_templates.get('DEFAULT', []))
        
        if not pos_templates:
            return None
        
        word_seed = int(hashlib.md5(word.encode()).hexdigest(), 16) % len(pos_templates)
        template = pos_templates[word_seed]
        
        return {
            'text': template.format(word=word),
            'source': '模板',
            'type': 'template'
        }
    
    def get_all_examples(self, token_data: Dict) -> List[Dict]:
        examples = []
        
        context = self.get_context_example(token_data)
        if context:
            examples.append(context)
        
        token = token_data.get('token', {})
        word = token.get('lemma', token.get('text', ''))
        pos = token.get('pos', '')
        
        if word and len(examples) < 3:
            template = self.get_template_example(word, pos)
            if template:
                examples.append(template)
        
        if not examples:
            examples.append({
                'text': f'[例句] {word}',
                'source': '系统',
                'type': 'fallback'
            })
        
        return examples