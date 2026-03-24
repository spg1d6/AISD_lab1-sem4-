def lzss_encode(data, window_size=1024, lookahead_buffer_size=16):
    compressed = bytearray()
    pos = 0

    # Словарь: байт -> список позиций
    index = {}

    while pos < len(data):
        window_start = max(0, pos - window_size)
        lookahead_end = min(pos + lookahead_buffer_size, len(data))

        best_length = 0
        best_offset = 0

        current_byte = data[pos]

        # Берём только позиции с таким же первым байтом
        candidates = index.get(current_byte, [])

        # Ограничиваем количество проверок (очень важно!)
        for i in reversed(candidates[-50:]):  # максимум 50 кандидатов
            if i < window_start:
                continue

            match_length = 0
            max_len = min(lookahead_end - pos, pos - i)

            # Быстрое сравнение
            while match_length < max_len and data[i + match_length] == data[pos + match_length]:
                match_length += 1

            if match_length > best_length:
                best_length = match_length
                best_offset = pos - i

            if best_length == lookahead_buffer_size:
                break  # максимум достигнут

        # Запись в индекс
        index.setdefault(current_byte, []).append(pos)

        if best_length >= 3:
            compressed.append(1)
            compressed.extend(best_offset.to_bytes(2, 'big'))
            compressed.extend(best_length.to_bytes(2, 'big'))
            pos += best_length
        else:
            compressed.append(0)
            compressed.append(current_byte)
            pos += 1

    return bytes(compressed)
def lzss_decode(compressed):
    decompressed = bytearray()
    pos = 0

    while pos < len(compressed):
        flag = compressed[pos]
        pos += 1

        if flag == 0:
            # литерал
            decompressed.append(compressed[pos])
            pos += 1
        else:
            # ссылка
            offset = int.from_bytes(compressed[pos:pos + 2], 'big')
            length = int.from_bytes(compressed[pos + 2:pos + 4], 'big')
            pos += 4

            start = len(decompressed) - offset
            for i in range(length):
                decompressed.append(decompressed[start + i])

    return bytes(decompressed)

def files():
    print('Выберете файл для сжатия\n1 - enwik7\n2 - текст на русском\n3 - exe файл\n4 - чб изображение\n5 - изображение в серых оттенках\n6 - цветное изображение')
    print(f'Ваш выбор: ')
    number = int(input())
    if number == 1: return "enwik7.txt", "lzss_enwik7_encoded.txt", "lzss_enwik7_decoded.txt"
    if number == 2: return "метро.txt", "lzss_метро_encoded.txt", "lzss_метро_decoded.txt"
    if number == 3: return "SafeMain.exe", "lzss_exe_encoded.txt", "lzss_exe_decoded.txt"
    if number == 4: return "blackW.bmp", "lzss_ЧБ_encoded.txt", "lzss_ЧБ_decoded.txt"
    if number == 5: return "Серый.bmp", "lzss_СЕРОЕ_encoded.txt", "lzss_СЕРОЕ_decoded.txt"
    if number == 6: return "Цвет.bmp", "lzss_ЦВЕТ_encoded.txt", "lzss_ЦВЕТ_decoded.txt"

file_1,file_2,file_3 = files()
def get_file_path(base_path, file_name):
    return f"{base_path}\\{file_name}"
base_path = r"C:\файлылаб"
file_name1 =  file_1
full_path1 = get_file_path(base_path, file_name1)
file_name2 =  file_2
full_path2 = get_file_path(base_path, file_name2)
file_name3 =  file_3
full_path3 = get_file_path(base_path, file_name3)

input_file = full_path1
compressed_file = full_path2
decompressed_file = full_path3

# print(lzss_encode(b'banana',1024,10))


def compress_and_decompress(input_file_path, compressed_file_path, decompressed_file_path):
    with open(input_file_path, 'rb') as file:
        original_data = file.read()
    en_data1= lzss_encode(original_data)
    with open(compressed_file_path, 'wb') as file:
        file.write(en_data1)
    with open(compressed_file_path, 'rb') as file:
        read_compressed_data = file.read()

    de_data1 = lzss_decode(read_compressed_data)
    with open(decompressed_file_path, 'wb') as file:
        file.write(de_data1)

    original_size = len(original_data)
    compressed_size = len(en_data1)
    compression_ratio = original_size / compressed_size if compressed_size != 0 else 0
    is_match = original_data == de_data1

    print(f"Исходный размер: {original_size}")
    print(f"Размер после сжатия: {compressed_size}")
    print(f"Коэффициент сжатия: {compression_ratio:.3f}")
    print(f"Декодированные данные правильные: {is_match}")
    print(f"Размер после декодирования: {len(de_data1)}")

compress_and_decompress(input_file, compressed_file, decompressed_file)
