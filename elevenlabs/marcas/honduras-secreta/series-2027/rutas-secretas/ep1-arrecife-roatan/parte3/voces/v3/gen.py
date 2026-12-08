import subprocess, json, sys
V = sys.argv[1]; K = 'kxciaQFruUCfRlKOJccs'; S = 'X5zAt2pdTQ6nPUKWHQHP'
L = [
 ('02_keila', K, 'es', "Hi, I'm Keila. Vengo del futuro para contarte la historia de mis bisabuelos."),
 ('03_keila', K, 'es', '¡Agárrense fuerte: nos vamos a mil ochocientos cincuenta y dos!'),
 ('04_keila', K, 'es', 'Muchas familias habían llegado de las Islas Caimán. Sembraban bananos, cocos y otras frutas tropicales, y los mandaban en goleta a Nueva Orleans.'),
 ('06_keila', K, 'es', 'Que eran suyas. Y no lo olvidó.'),
 ('07_keila', K, 'es', 'Años después, Gran Bretaña y Honduras firmaron el tratado Wáik Cruz. Las islas se cedieron a Honduras.'),
 ('08_keila', K, 'es', 'Ese día la isla cambió de bandera… pero la gente se quedó.'),
 ('09_keila', K, 'es', '«Las islas que habitáis han sido restituidas a Honduras, su legítimo dueño…»'),
 ('10_keila', K, 'es', 'Desde entonces somos isleños… y somos hondureños.'),
 ('10_keila_b', K, 'es', 'Él pregunta: ¿por qué en el futuro nos llaman caracoles? Eso… en la próxima parte.'),
 ('02_samuel_en', S, 'en', 'Hi, my name is Samuel, and I brought my great-grandniece from the future so she can translate.'),
 ('06_samuel_en', S, 'en', 'That day they said the islands were an English colony. What did Honduras think about that?'),
 ('10_samuel_en', S, 'en', 'Do you know why they call us caracoles?'),
]
ONLY = set(sys.argv[2:])
for i, v, lang, t in L:
    if ONLY and i not in ONLY: continue
    mp = f'{V}/{i}.mp3'
    subprocess.run(['python3', 'el.py', 'tts', t, '-o', mp, '--voice', v, '--model', 'eleven_v4', '--lang', lang], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp, '-ar', '44100', f'{V}/{i}.wav'], check=True)
    subprocess.run(['python3', 'el.py', 'stt', mp, '-o', f'{V}/st_{i}.json', '--lang', lang], check=True, stdout=subprocess.DEVNULL)
    w = [x for x in json.load(open(f'{V}/st_{i}.json'))['words'] if x.get('type') == 'word']
    print(i, round(w[0]['start'], 2), round(w[-1]['end'], 2), '|', ' '.join(x['text'] for x in w))
