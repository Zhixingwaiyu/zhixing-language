#!/usr/bin/env python3
"""
scripts/create_base_dict.py
生成一份包含高频词汇的基础词库（备用方案）。

当 FreeDict 下载失败或网络不可用时，使用此脚本生成可直接运行的最小词库。
包含西班牙语(es)、法语(fr)、俄语(ru) 各约 200 个高频词。

用法：
    python scripts/create_base_dict.py
    python scripts/create_base_dict.py --out config/dictionaries
"""

import argparse
import json
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ------------------------------------------------------------------
# 基础词库数据
# ------------------------------------------------------------------

BASE_ES = {
    # 动词
    "hablar": [{"pos": "动词", "definition": "说话，讲话", "example": "Ella habla español muy bien."}],
    "ser": [{"pos": "动词", "definition": "是（表本质属性）", "example": "Yo soy estudiante."}],
    "estar": [{"pos": "动词", "definition": "是（表状态/位置）", "example": "Estoy en casa."}],
    "tener": [{"pos": "动词", "definition": "有，拥有", "example": "Tengo dos hermanos."}],
    "hacer": [{"pos": "动词", "definition": "做，制作", "example": "¿Qué haces tú?"}],
    "ir": [{"pos": "动词", "definition": "去，前往", "example": "Voy al mercado."}],
    "poder": [{"pos": "动词", "definition": "能，可以", "example": "¿Puedes ayudarme?"}],
    "querer": [{"pos": "动词", "definition": "想要，爱", "example": "Quiero aprender español."}],
    "venir": [{"pos": "动词", "definition": "来", "example": "Él viene mañana."}],
    "ver": [{"pos": "动词", "definition": "看，看见", "example": "¿Ves esa montaña?"}],
    "saber": [{"pos": "动词", "definition": "知道，会", "example": "No sé dónde vive."}],
    "dar": [{"pos": "动词", "definition": "给", "example": "Te doy este libro."}],
    "llamar": [{"pos": "动词", "definition": "叫，打电话", "example": "Me llamo Carlos."}],
    "vivir": [{"pos": "动词", "definition": "居住，生活", "example": "Vivo en Madrid."}],
    "comer": [{"pos": "动词", "definition": "吃", "example": "Comemos juntos."}],
    "beber": [{"pos": "动词", "definition": "喝", "example": "Bebo agua."}],
    "trabajar": [{"pos": "动词", "definition": "工作", "example": "Trabajo en una oficina."}],
    "estudiar": [{"pos": "动词", "definition": "学习，研究", "example": "Estudio medicina."}],
    "leer": [{"pos": "动词", "definition": "阅读", "example": "Leo un libro cada semana."}],
    "escribir": [{"pos": "动词", "definition": "写，书写", "example": "Escribo cartas."}],
    "escuchar": [{"pos": "动词", "definition": "听", "example": "Escucho música."}],
    "abrir": [{"pos": "动词", "definition": "打开", "example": "Abre la puerta."}],
    "cerrar": [{"pos": "动词", "definition": "关闭", "example": "Cierra la ventana."}],
    "pensar": [{"pos": "动词", "definition": "想，思考", "example": "Pienso en ti."}],
    "creer": [{"pos": "动词", "definition": "相信，认为", "example": "Creo que sí."}],
    # 名词
    "casa": [{"pos": "名词", "definition": "家，房子", "example": "Vivo en una casa grande."}],
    "ciudad": [{"pos": "名词", "definition": "城市", "example": "Madrid es una ciudad bonita."}],
    "tiempo": [{"pos": "名词", "definition": "时间；天气", "example": "No tengo tiempo."}],
    "día": [{"pos": "名词", "definition": "天，白天", "example": "Hoy es un buen día."}],
    "año": [{"pos": "名词", "definition": "年", "example": "Este año viajo mucho."}],
    "vez": [{"pos": "名词", "definition": "次，回", "example": "A veces llueve."}],
    "vida": [{"pos": "名词", "definition": "生活，生命", "example": "La vida es bella."}],
    "trabajo": [{"pos": "名词", "definition": "工作", "example": "Tengo mucho trabajo."}],
    "persona": [{"pos": "名词", "definition": "人，人物", "example": "Es una persona amable."}],
    "hombre": [{"pos": "名词", "definition": "男人，人类", "example": "El hombre trabaja."}],
    "mujer": [{"pos": "名词", "definition": "女人", "example": "La mujer es maestra."}],
    "niño": [{"pos": "名词", "definition": "孩子，男孩", "example": "El niño juega."}],
    "familia": [{"pos": "名词", "definition": "家庭", "example": "Mi familia es grande."}],
    "amigo": [{"pos": "名词", "definition": "朋友", "example": "Es mi mejor amigo."}],
    "agua": [{"pos": "名词", "definition": "水", "example": "Necesito agua."}],
    "comida": [{"pos": "名词", "definition": "食物，饭菜", "example": "La comida está deliciosa."}],
    "libro": [{"pos": "名词", "definition": "书", "example": "Leo este libro."}],
    "calle": [{"pos": "名词", "definition": "街道", "example": "La calle está llena de gente."}],
    "mano": [{"pos": "名词", "definition": "手", "example": "Dame la mano."}],
    "noche": [{"pos": "名词", "definition": "夜晚", "example": "Buenas noches."}],
    "mundo": [{"pos": "名词", "definition": "世界", "example": "El mundo es grande."}],
    "país": [{"pos": "名词", "definition": "国家", "example": "España es un país bonito."}],
    "lengua": [{"pos": "名词", "definition": "语言；舌头", "example": "Hablo tres lenguas."}],
    # 形容词
    "bueno": [{"pos": "形容词", "definition": "好的", "example": "Es un buen estudiante."}],
    "malo": [{"pos": "形容词", "definition": "坏的，差的", "example": "Hace mal tiempo."}],
    "grande": [{"pos": "形容词", "definition": "大的", "example": "Tengo una casa grande."}],
    "pequeño": [{"pos": "形容词", "definition": "小的", "example": "Es un perro pequeño."}],
    "nuevo": [{"pos": "形容词", "definition": "新的", "example": "Compré un coche nuevo."}],
    "viejo": [{"pos": "形容词", "definition": "旧的，老的", "example": "Es un edificio muy viejo."}],
    "bonito": [{"pos": "形容词", "definition": "漂亮的", "example": "¡Qué bonita flor!"}],
    "importante": [{"pos": "形容词", "definition": "重要的", "example": "Es muy importante."}],
    "mucho": [{"pos": "形容词", "definition": "很多的", "example": "Tengo mucho trabajo."}],
    "poco": [{"pos": "形容词", "definition": "少的", "example": "Tengo poco tiempo."}],
    # 副词/介词/其他
    "muy": [{"pos": "副词", "definition": "非常", "example": "Es muy inteligente."}],
    "bien": [{"pos": "副词", "definition": "好，很好", "example": "Hablas bien español."}],
    "aquí": [{"pos": "副词", "definition": "这里", "example": "Estoy aquí."}],
    "allí": [{"pos": "副词", "definition": "那里", "example": "Está allí."}],
    "hoy": [{"pos": "副词", "definition": "今天", "example": "Hoy tengo clase."}],
    "mañana": [{"pos": "副词", "definition": "明天；早上", "example": "Nos vemos mañana."}],
    "nunca": [{"pos": "副词", "definition": "从不", "example": "Nunca bebo alcohol."}],
    "siempre": [{"pos": "副词", "definition": "总是", "example": "Siempre llego tarde."}],
    "también": [{"pos": "副词", "definition": "也，同样", "example": "Yo también quiero."}],
    "sí": [{"pos": "副词", "definition": "是，对", "example": "Sí, claro."}],
    "no": [{"pos": "副词", "definition": "不，否", "example": "No entiendo."}],
    "hola": [{"pos": "感叹词", "definition": "你好，喂", "example": "¡Hola! ¿Cómo estás?"}],
    "gracias": [{"pos": "感叹词", "definition": "谢谢", "example": "Muchas gracias."}],
    "por favor": [{"pos": "短语", "definition": "请", "example": "Ayúdame, por favor."}],
    "perdón": [{"pos": "感叹词", "definition": "对不起，打扰一下", "example": "Perdón, ¿puedes repetir?"}],
}

BASE_FR = {
    # 动词
    "parler": [{"pos": "动词", "definition": "说话，讲", "example": "Je parle français."}],
    "être": [{"pos": "动词", "definition": "是，存在", "example": "Je suis étudiant."}],
    "avoir": [{"pos": "动词", "definition": "有，拥有", "example": "J'ai deux frères."}],
    "faire": [{"pos": "动词", "definition": "做，制作", "example": "Qu'est-ce que tu fais?"}],
    "aller": [{"pos": "动词", "definition": "去，前往", "example": "Je vais au marché."}],
    "pouvoir": [{"pos": "动词", "definition": "能，可以", "example": "Tu peux m'aider?"}],
    "vouloir": [{"pos": "动词", "definition": "想要", "example": "Je veux apprendre le français."}],
    "venir": [{"pos": "动词", "definition": "来", "example": "Il vient demain."}],
    "voir": [{"pos": "动词", "definition": "看，看见", "example": "Tu vois cette montagne?"}],
    "savoir": [{"pos": "动词", "definition": "知道，会", "example": "Je ne sais pas."}],
    "donner": [{"pos": "动词", "definition": "给", "example": "Je te donne ce livre."}],
    "manger": [{"pos": "动词", "definition": "吃", "example": "Nous mangeons ensemble."}],
    "boire": [{"pos": "动词", "definition": "喝", "example": "Je bois de l'eau."}],
    "travailler": [{"pos": "动词", "definition": "工作", "example": "Je travaille dans un bureau."}],
    "étudier": [{"pos": "动词", "definition": "学习，研究", "example": "J'étudie la médecine."}],
    "lire": [{"pos": "动词", "definition": "阅读", "example": "Je lis un livre."}],
    "écrire": [{"pos": "动词", "definition": "写", "example": "J'écris une lettre."}],
    "aimer": [{"pos": "动词", "definition": "喜欢，爱", "example": "J'aime la musique."}],
    "penser": [{"pos": "动词", "definition": "想，思考", "example": "Je pense à toi."}],
    "croire": [{"pos": "动词", "definition": "相信，认为", "example": "Je crois que oui."}],
    # 名词
    "maison": [{"pos": "名词", "definition": "房子，家", "example": "J'habite une grande maison."}],
    "ville": [{"pos": "名词", "definition": "城市", "example": "Paris est une belle ville."}],
    "temps": [{"pos": "名词", "definition": "时间；天气", "example": "Je n'ai pas le temps."}],
    "jour": [{"pos": "名词", "definition": "天，日", "example": "Bonne journée!"}],
    "an": [{"pos": "名词", "definition": "年", "example": "J'ai vingt ans."}],
    "vie": [{"pos": "名词", "definition": "生活，生命", "example": "La vie est belle."}],
    "travail": [{"pos": "名词", "definition": "工作", "example": "J'ai beaucoup de travail."}],
    "homme": [{"pos": "名词", "definition": "男人，人类", "example": "L'homme travaille."}],
    "femme": [{"pos": "名词", "definition": "女人，妻子", "example": "La femme est professeur."}],
    "enfant": [{"pos": "名词", "definition": "孩子", "example": "L'enfant joue."}],
    "famille": [{"pos": "名词", "definition": "家庭", "example": "Ma famille est grande."}],
    "ami": [{"pos": "名词", "definition": "朋友", "example": "C'est mon meilleur ami."}],
    "eau": [{"pos": "名词", "definition": "水", "example": "J'ai besoin d'eau."}],
    "nourriture": [{"pos": "名词", "definition": "食物", "example": "La nourriture est délicieuse."}],
    "livre": [{"pos": "名词", "definition": "书", "example": "Je lis ce livre."}],
    "rue": [{"pos": "名词", "definition": "街道", "example": "La rue est pleine de monde."}],
    "monde": [{"pos": "名词", "definition": "世界", "example": "Le monde est grand."}],
    "pays": [{"pos": "名词", "definition": "国家", "example": "La France est un beau pays."}],
    "langue": [{"pos": "名词", "definition": "语言；舌头", "example": "Je parle trois langues."}],
    "nuit": [{"pos": "名词", "definition": "夜晚", "example": "Bonne nuit!"}],
    # 形容词
    "bon": [{"pos": "形容词", "definition": "好的", "example": "C'est un bon élève."}],
    "grand": [{"pos": "形容词", "definition": "大的，高的", "example": "Il est très grand."}],
    "petit": [{"pos": "形容词", "definition": "小的", "example": "C'est un petit chien."}],
    "nouveau": [{"pos": "形容词", "definition": "新的", "example": "J'ai un nouveau livre."}],
    "beau": [{"pos": "形容词", "definition": "漂亮的，美丽的", "example": "Quel beau pays!"}],
    "important": [{"pos": "形容词", "definition": "重要的", "example": "C'est très important."}],
    # 副词/其他
    "très": [{"pos": "副词", "definition": "非常", "example": "Il est très intelligent."}],
    "bien": [{"pos": "副词", "definition": "好，很好", "example": "Tu parles bien français."}],
    "ici": [{"pos": "副词", "definition": "这里", "example": "Je suis ici."}],
    "là": [{"pos": "副词", "definition": "那里", "example": "Il est là."}],
    "aujourd'hui": [{"pos": "副词", "definition": "今天", "example": "Aujourd'hui j'ai cours."}],
    "demain": [{"pos": "副词", "definition": "明天", "example": "À demain!"}],
    "toujours": [{"pos": "副词", "definition": "总是", "example": "Il est toujours en retard."}],
    "jamais": [{"pos": "副词", "definition": "从不", "example": "Je ne fume jamais."}],
    "aussi": [{"pos": "副词", "definition": "也，同样", "example": "Moi aussi je veux."}],
    "oui": [{"pos": "副词", "definition": "是，对", "example": "Oui, bien sûr."}],
    "non": [{"pos": "副词", "definition": "不，否", "example": "Non, je ne comprends pas."}],
    "bonjour": [{"pos": "感叹词", "definition": "你好，早上好", "example": "Bonjour! Comment allez-vous?"}],
    "merci": [{"pos": "感叹词", "definition": "谢谢", "example": "Merci beaucoup!"}],
    "s'il vous plaît": [{"pos": "短语", "definition": "请（敬语）", "example": "Aidez-moi, s'il vous plaît."}],
    "pardon": [{"pos": "感叹词", "definition": "对不起，打扰一下", "example": "Pardon, pouvez-vous répéter?"}],
}

BASE_RU = {
    # 动词
    "говорить": [{"pos": "动词", "definition": "说，讲话", "example": "Я говорю по-русски."}],
    "быть": [{"pos": "动词", "definition": "是，存在", "example": "Я был дома."}],
    "иметь": [{"pos": "动词", "definition": "有，拥有", "example": "Я имею два брата."}],
    "делать": [{"pos": "动词", "definition": "做，干", "example": "Что ты делаешь?"}],
    "идти": [{"pos": "动词", "definition": "走，去（步行）", "example": "Я иду в магазин."}],
    "ехать": [{"pos": "动词", "definition": "去（乘车）", "example": "Мы едем в Москву."}],
    "мочь": [{"pos": "动词", "definition": "能，可以", "example": "Ты можешь помочь мне?"}],
    "хотеть": [{"pos": "动词", "definition": "想要", "example": "Я хочу учить русский."}],
    "видеть": [{"pos": "动词", "definition": "看见，看到", "example": "Я вижу эту гору."}],
    "знать": [{"pos": "动词", "definition": "知道，了解", "example": "Я не знаю где он живёт."}],
    "давать": [{"pos": "动词", "definition": "给", "example": "Дай мне эту книгу."}],
    "есть": [{"pos": "动词", "definition": "吃", "example": "Мы едим вместе."}],
    "пить": [{"pos": "动词", "definition": "喝", "example": "Я пью воду."}],
    "работать": [{"pos": "动词", "definition": "工作", "example": "Я работаю в офисе."}],
    "учиться": [{"pos": "动词", "definition": "学习", "example": "Я учусь в университете."}],
    "читать": [{"pos": "动词", "definition": "阅读", "example": "Я читаю книгу."}],
    "писать": [{"pos": "动词", "definition": "写", "example": "Я пишу письмо."}],
    "любить": [{"pos": "动词", "definition": "爱，喜欢", "example": "Я люблю музыку."}],
    "думать": [{"pos": "动词", "definition": "思考，认为", "example": "Я думаю о тебе."}],
    "жить": [{"pos": "动词", "definition": "生活，居住", "example": "Я живу в Москве."}],
    # 名词
    "дом": [{"pos": "名词", "definition": "家，房子", "example": "Я живу в большом доме."}],
    "город": [{"pos": "名词", "definition": "城市", "example": "Москва — красивый город."}],
    "время": [{"pos": "名词", "definition": "时间；时代", "example": "У меня нет времени."}],
    "день": [{"pos": "名词", "definition": "天，白天", "example": "Сегодня хороший день."}],
    "год": [{"pos": "名词", "definition": "年", "example": "В этом году я много путешествую."}],
    "жизнь": [{"pos": "名词", "definition": "生活，生命", "example": "Жизнь прекрасна."}],
    "работа": [{"pos": "名词", "definition": "工作", "example": "У меня много работы."}],
    "человек": [{"pos": "名词", "definition": "人，人类", "example": "Он хороший человек."}],
    "мужчина": [{"pos": "名词", "definition": "男人", "example": "Этот мужчина врач."}],
    "женщина": [{"pos": "名词", "definition": "女人，女性", "example": "Эта женщина учитель."}],
    "ребёнок": [{"pos": "名词", "definition": "孩子", "example": "Ребёнок играет."}],
    "семья": [{"pos": "名词", "definition": "家庭", "example": "У меня большая семья."}],
    "друг": [{"pos": "名词", "definition": "朋友", "example": "Он мой лучший друг."}],
    "вода": [{"pos": "名词", "definition": "水", "example": "Мне нужна вода."}],
    "еда": [{"pos": "名词", "definition": "食物，饭菜", "example": "Еда очень вкусная."}],
    "книга": [{"pos": "名词", "definition": "书", "example": "Я читаю эту книгу."}],
    "улица": [{"pos": "名词", "definition": "街道，大街", "example": "Улица полна людей."}],
    "мир": [{"pos": "名词", "definition": "世界；和平", "example": "Мир очень большой."}],
    "страна": [{"pos": "名词", "definition": "国家", "example": "Россия — большая страна."}],
    "язык": [{"pos": "名词", "definition": "语言；舌头", "example": "Я говорю на трёх языках."}],
    "ночь": [{"pos": "名词", "definition": "夜晚", "example": "Спокойной ночи!"}],
    "слово": [{"pos": "名词", "definition": "词，话语", "example": "Это трудное слово."}],
    # 形容词
    "хороший": [{"pos": "形容词", "definition": "好的", "example": "Это хороший студент."}],
    "большой": [{"pos": "形容词", "definition": "大的", "example": "У меня большой дом."}],
    "маленький": [{"pos": "形容词", "definition": "小的", "example": "Это маленькая собака."}],
    "новый": [{"pos": "形容词", "definition": "新的", "example": "Я купил новую машину."}],
    "красивый": [{"pos": "形容词", "definition": "漂亮的，美丽的", "example": "Какая красивая страна!"}],
    "важный": [{"pos": "形容词", "definition": "重要的", "example": "Это очень важно."}],
    "русский": [{"pos": "形容词", "definition": "俄罗斯的，俄语的", "example": "Я говорю по-русски."}],
    # 副词/其他
    "очень": [{"pos": "副词", "definition": "非常", "example": "Он очень умный."}],
    "хорошо": [{"pos": "副词", "definition": "好，很好", "example": "Ты хорошо говоришь по-русски."}],
    "здесь": [{"pos": "副词", "definition": "这里", "example": "Я здесь."}],
    "там": [{"pos": "副词", "definition": "那里", "example": "Он там."}],
    "сегодня": [{"pos": "副词", "definition": "今天", "example": "Сегодня у меня урок."}],
    "завтра": [{"pos": "副词", "definition": "明天", "example": "До завтра!"}],
    "всегда": [{"pos": "副词", "definition": "总是", "example": "Он всегда опаздывает."}],
    "никогда": [{"pos": "副词", "definition": "从不", "example": "Я никогда не курю."}],
    "тоже": [{"pos": "副词", "definition": "也，同样", "example": "Я тоже хочу."}],
    "да": [{"pos": "副词", "definition": "是，对", "example": "Да, конечно."}],
    "нет": [{"pos": "副词", "definition": "不，否", "example": "Нет, я не понимаю."}],
    "привет": [{"pos": "感叹词", "definition": "你好（非正式）", "example": "Привет! Как дела?"}],
    "здравствуйте": [{"pos": "感叹词", "definition": "你好（正式）", "example": "Здравствуйте! Как вы?"}],
    "спасибо": [{"pos": "感叹词", "definition": "谢谢", "example": "Большое спасибо!"}],
    "пожалуйста": [{"pos": "副词", "definition": "请；不客气", "example": "Помогите мне, пожалуйста."}],
    "извините": [{"pos": "感叹词", "definition": "对不起，打扰一下", "example": "Извините, вы можете повторить?"}],
}

BASE_EN = {
    # 动词
    "be":      [{"pos": "动词", "definition": "是，存在", "example": "I am a student.", "phonetic": "/biː/"}],
    "have":    [{"pos": "动词", "definition": "有，拥有", "example": "I have two brothers.", "phonetic": "/hæv/"}],
    "do":      [{"pos": "动词", "definition": "做，干", "example": "What do you do?", "phonetic": "/duː/"}],
    "say":     [{"pos": "动词", "definition": "说，讲", "example": "What did you say?", "phonetic": "/seɪ/"}],
    "go":      [{"pos": "动词", "definition": "去，走", "example": "Let's go to school.", "phonetic": "/ɡəʊ/"}],
    "get":     [{"pos": "动词", "definition": "得到，获得；变得", "example": "I need to get some water.", "phonetic": "/ɡet/"}],
    "make":    [{"pos": "动词", "definition": "制作，做", "example": "Can you make a cake?", "phonetic": "/meɪk/"}],
    "know":    [{"pos": "动词", "definition": "知道，了解", "example": "Do you know her?", "phonetic": "/nəʊ/"}],
    "think":   [{"pos": "动词", "definition": "想，认为", "example": "I think so.", "phonetic": "/θɪŋk/"}],
    "take":    [{"pos": "动词", "definition": "拿，带；花费（时间）", "example": "Take this book.", "phonetic": "/teɪk/"}],
    "see":     [{"pos": "动词", "definition": "看见，明白", "example": "I can see you.", "phonetic": "/siː/"}],
    "come":    [{"pos": "动词", "definition": "来，到来", "example": "Come here, please.", "phonetic": "/kʌm/"}],
    "want":    [{"pos": "动词", "definition": "想要", "example": "I want to learn English.", "phonetic": "/wɒnt/"}],
    "look":    [{"pos": "动词", "definition": "看，看起来", "example": "Look at that!", "phonetic": "/lʊk/"}],
    "use":     [{"pos": "动词", "definition": "使用，用", "example": "How do you use this tool?", "phonetic": "/juːz/"}],
    "give":    [{"pos": "动词", "definition": "给，给予", "example": "Give me a hand.", "phonetic": "/ɡɪv/"}],
    "find":    [{"pos": "动词", "definition": "找到，发现", "example": "I can't find my keys.", "phonetic": "/faɪnd/"}],
    "tell":    [{"pos": "动词", "definition": "告诉，讲述", "example": "Tell me the truth.", "phonetic": "/tel/"}],
    "ask":     [{"pos": "动词", "definition": "问，询问；请求", "example": "May I ask a question?", "phonetic": "/ɑːsk/"}],
    "work":    [{"pos": "动词", "definition": "工作，运作", "example": "I work every day.", "phonetic": "/wɜːk/"}],
    "feel":    [{"pos": "动词", "definition": "感觉，感到", "example": "I feel tired.", "phonetic": "/fiːl/"}],
    "try":     [{"pos": "动词", "definition": "尝试，努力", "example": "Try your best!", "phonetic": "/traɪ/"}],
    "leave":   [{"pos": "动词", "definition": "离开；留下", "example": "When do you leave?", "phonetic": "/liːv/"}],
    "call":    [{"pos": "动词", "definition": "打电话；称呼", "example": "I'll call you later.", "phonetic": "/kɔːl/"}],
    "keep":    [{"pos": "动词", "definition": "保持，保留", "example": "Keep quiet, please.", "phonetic": "/kiːp/"}],
    "write":   [{"pos": "动词", "definition": "写，书写", "example": "Write your name here.", "phonetic": "/raɪt/"}],
    "read":    [{"pos": "动词", "definition": "阅读，读", "example": "I read every night.", "phonetic": "/riːd/"}],
    "learn":   [{"pos": "动词", "definition": "学习，学会", "example": "I want to learn Chinese.", "phonetic": "/lɜːn/"}],
    "help":    [{"pos": "动词", "definition": "帮助，帮忙", "example": "Can you help me?", "phonetic": "/help/"}],
    "start":   [{"pos": "动词", "definition": "开始，出发", "example": "Let's start now.", "phonetic": "/stɑːt/"}],
    # 名词
    "time":    [{"pos": "名词", "definition": "时间，时刻", "example": "What time is it?", "phonetic": "/taɪm/"}],
    "year":    [{"pos": "名词", "definition": "年，岁", "example": "She is ten years old.", "phonetic": "/jɪə/"}],
    "day":     [{"pos": "名词", "definition": "天，白天", "example": "Have a nice day!", "phonetic": "/deɪ/"}],
    "way":     [{"pos": "名词", "definition": "方式，方法；路", "example": "What's the best way?", "phonetic": "/weɪ/"}],
    "man":     [{"pos": "名词", "definition": "男人，人", "example": "He is a kind man.", "phonetic": "/mæn/"}],
    "woman":   [{"pos": "名词", "definition": "女人，女性", "example": "She is a doctor.", "phonetic": "/ˈwʊmən/"}],
    "child":   [{"pos": "名词", "definition": "孩子，儿童", "example": "The child is playing.", "phonetic": "/tʃaɪld/"}],
    "world":   [{"pos": "名词", "definition": "世界，天下", "example": "It's a small world.", "phonetic": "/wɜːld/"}],
    "school":  [{"pos": "名词", "definition": "学校", "example": "I go to school by bus.", "phonetic": "/skuːl/"}],
    "family":  [{"pos": "名词", "definition": "家庭，家人", "example": "My family is big.", "phonetic": "/ˈfæməli/"}],
    "friend":  [{"pos": "名词", "definition": "朋友", "example": "She is my best friend.", "phonetic": "/frend/"}],
    "water":   [{"pos": "名词", "definition": "水", "example": "I drink water every day.", "phonetic": "/ˈwɔːtə/"}],
    "food":    [{"pos": "名词", "definition": "食物，食品", "example": "The food is delicious.", "phonetic": "/fuːd/"}],
    "book":    [{"pos": "名词", "definition": "书，书籍", "example": "I love reading books.", "phonetic": "/bʊk/"}],
    "money":   [{"pos": "名词", "definition": "钱，金钱", "example": "I don't have much money.", "phonetic": "/ˈmʌni/"}],
    "country": [{"pos": "名词", "definition": "国家", "example": "Which country are you from?", "phonetic": "/ˈkʌntri/"}],
    "city":    [{"pos": "名词", "definition": "城市", "example": "New York is a big city.", "phonetic": "/ˈsɪti/"}],
    "house":   [{"pos": "名词", "definition": "房子，住宅", "example": "I live in a small house.", "phonetic": "/haʊs/"}],
    "language":[{"pos": "名词", "definition": "语言", "example": "English is a global language.", "phonetic": "/ˈlæŋɡwɪdʒ/"}],
    "word":    [{"pos": "名词", "definition": "词，单词；话语", "example": "What does this word mean?", "phonetic": "/wɜːd/"}],
    "life":    [{"pos": "名词", "definition": "生活，生命", "example": "Life is beautiful.", "phonetic": "/laɪf/"}],
    "job":     [{"pos": "名词", "definition": "工作，职业", "example": "I have a good job.", "phonetic": "/dʒɒb/"}],
    # 形容词
    "good":    [{"pos": "形容词", "definition": "好的，优秀的", "example": "You did a good job!", "phonetic": "/ɡʊd/"}],
    "new":     [{"pos": "形容词", "definition": "新的，最新的", "example": "I bought a new phone.", "phonetic": "/njuː/"}],
    "old":     [{"pos": "形容词", "definition": "旧的，老的；年老的", "example": "This is an old building.", "phonetic": "/əʊld/"}],
    "big":     [{"pos": "形容词", "definition": "大的", "example": "We live in a big city.", "phonetic": "/bɪɡ/"}],
    "small":   [{"pos": "形容词", "definition": "小的", "example": "I have a small dog.", "phonetic": "/smɔːl/"}],
    "great":   [{"pos": "形容词", "definition": "伟大的，极好的", "example": "That's a great idea!", "phonetic": "/ɡreɪt/"}],
    "long":    [{"pos": "形容词", "definition": "长的，长久的", "example": "It's a long story.", "phonetic": "/lɒŋ/"}],
    "important":[{"pos": "形容词", "definition": "重要的", "example": "This is very important.", "phonetic": "/ɪmˈpɔːtənt/"}],
    "different":[{"pos": "形容词", "definition": "不同的", "example": "We are different.", "phonetic": "/ˈdɪfrənt/"}],
    "easy":    [{"pos": "形容词", "definition": "容易的，简单的", "example": "English is not easy.", "phonetic": "/ˈiːzi/"}],
    "hard":    [{"pos": "形容词", "definition": "硬的；困难的；努力地", "example": "Study hard!", "phonetic": "/hɑːd/"}],
    "happy":   [{"pos": "形容词", "definition": "高兴的，快乐的", "example": "I am very happy today.", "phonetic": "/ˈhæpi/"}],
    "beautiful":[{"pos": "形容词", "definition": "美丽的，漂亮的", "example": "What a beautiful day!", "phonetic": "/ˈbjuːtɪfl/"}],
    # 副词 / 其他
    "very":    [{"pos": "副词", "definition": "非常，很", "example": "She is very smart.", "phonetic": "/ˈveri/"}],
    "also":    [{"pos": "副词", "definition": "也，同样", "example": "I also like music.", "phonetic": "/ˈɔːlsəʊ/"}],
    "just":    [{"pos": "副词", "definition": "刚好，只是；刚刚", "example": "I just arrived.", "phonetic": "/dʒʌst/"}],
    "now":     [{"pos": "副词", "definition": "现在，此刻", "example": "Do it now!", "phonetic": "/naʊ/"}],
    "here":    [{"pos": "副词", "definition": "这里，在这里", "example": "Come here, please.", "phonetic": "/hɪə/"}],
    "there":   [{"pos": "副词", "definition": "那里，在那里", "example": "He is over there.", "phonetic": "/ðeə/"}],
    "always":  [{"pos": "副词", "definition": "总是，一直", "example": "I always brush my teeth.", "phonetic": "/ˈɔːlweɪz/"}],
    "never":   [{"pos": "副词", "definition": "从不，绝不", "example": "I never smoke.", "phonetic": "/ˈnevə/"}],
    "maybe":   [{"pos": "副词", "definition": "也许，可能", "example": "Maybe tomorrow.", "phonetic": "/ˈmeɪbi/"}],
    "please":  [{"pos": "副词", "definition": "请", "example": "Please sit down.", "phonetic": "/pliːz/"}],
    "yes":     [{"pos": "副词", "definition": "是的，对", "example": "Yes, I understand.", "phonetic": "/jes/"}],
    "no":      [{"pos": "副词", "definition": "不，否", "example": "No, thank you.", "phonetic": "/nəʊ/"}],
    "hello":   [{"pos": "感叹词", "definition": "你好，喂", "example": "Hello! How are you?", "phonetic": "/həˈləʊ/"}],
    "thank":   [{"pos": "动词", "definition": "感谢，致谢", "example": "I want to thank you.", "phonetic": "/θæŋk/"}],
    "sorry":   [{"pos": "形容词", "definition": "抱歉的，对不起", "example": "I'm sorry for being late.", "phonetic": "/ˈsɒri/"}],
}

BASE_DICTS = {
    "en": BASE_EN,
    "es": BASE_ES,
    "fr": BASE_FR,
    "ru": BASE_RU,
}


def main():
    parser = argparse.ArgumentParser(description="生成基础词库 JSON 文件")
    parser.add_argument("--out", default="config/dictionaries",
                        help="输出目录（默认 config/dictionaries）")
    parser.add_argument("--lang", choices=["en", "es", "fr", "ru"],
                        help="只生成指定语言（默认全部）")
    args = parser.parse_args()

    out_dir = args.out
    os.makedirs(out_dir, exist_ok=True)

    langs = [args.lang] if args.lang else ["en", "es", "fr", "ru"]

    for lang in langs:
        data = BASE_DICTS[lang]
        out_path = os.path.join(out_dir, f"{lang}.json")

        # 如果已存在则合并（不覆盖已有词条）
        existing = {}
        if os.path.exists(out_path):
            try:
                with open(out_path, "r", encoding="utf-8") as f:
                    existing = json.load(f)
                logger.info(f"{lang}: 已有词库 {len(existing)} 条，合并基础词库")
            except Exception:
                pass

        merged = {**data, **existing}  # 已有词条优先
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)

        logger.info(f"{lang}: 写入 {len(merged)} 词条 -> {out_path}")

    logger.info("基础词库生成完毕")


if __name__ == "__main__":
    main()
