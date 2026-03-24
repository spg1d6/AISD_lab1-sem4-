import os
def lzw_encode(data: bytes) -> bytes:
    dictionary = {(i,): i for i in range(256)}
    dict_size = 256

    current = (data[0],)
    compressed_data = bytearray()

    for byte in data[1:]:
        current_plus = current + (byte,)
        if current_plus in dictionary:
            current = current_plus
        else:
            compressed_data.extend(dictionary[current].to_bytes(4, 'big'))
            dictionary[current_plus] = dict_size
            dict_size += 1
            current = (byte,)

    compressed_data.extend(dictionary[current].to_bytes(4, 'big'))
    return bytes(compressed_data)


def lzw_decode(compressed_data: bytes) -> bytes:
    dictionary = {i: bytes([i]) for i in range(256)}
    dict_size = 256

    result = bytearray()

    # читаем первый код
    i = 0
    prev_code = int.from_bytes(compressed_data[i:i+4], 'big')
    i += 4

    result.extend(dictionary[prev_code])

    while i < len(compressed_data):
        code = int.from_bytes(compressed_data[i:i+4], 'big')
        i += 4

        if code in dictionary:
            entry = dictionary[code]
        elif code == dict_size:
            entry = dictionary[prev_code] + dictionary[prev_code][:1]
        else:
            raise ValueError("Ошибка декодирования LZW")

        result.extend(entry)

        dictionary[dict_size] = dictionary[prev_code] + entry[:1]
        dict_size += 1

        prev_code = code

    return bytes(result)

def files():
    print('Выберете файл для сжатия\n1 - enwik7\n2 - текст на русском\n3 - exe файл\n4 - чб изображение\n5 - изображение в серых оттенках\n6 - цветное изображение')
    print(f'Ваш выбор: ')
    number = int(input())
    if number == 1: return "enwik7.txt", "lzw_enwik7_encoded.txt", "lzw_enwik7_decoded.txt"
    if number == 2: return "метро.txt", "lzw_метро_encoded.txt", "lzw_метро_decoded.txt"
    if number == 3: return "SafeMain.exe", "lzw_exe_encoded.txt", "lzw_exe_decoded.txt"
    if number == 4: return "blackW.bmp", "lzw_ЧБ_encoded.txt", "lzw_ЧБ_decoded.txt"
    if number == 5: return "Серый.bmp", "lzw_СЕРОЕ_encoded.txt", "lzw_СЕРОЕ_decoded.txt"
    if number == 6: return "Цвет.bmp", "lzw_ЦВЕТ_encoded.txt", "lzw_ЦВЕТ_decoded.txt"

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

def compress_and_decompress(input_file, compressed_file, decompressed_file):
    with open(input_file, 'rb') as f1:
        orig_data = f1.read()

    en_data = lzw_encode(orig_data)
    with open(compressed_file, 'wb') as f2:
        f2.write(en_data)

    orig_size = os.path.getsize(input_file)
    compressed_size = os.path.getsize(compressed_file)
    ratio = orig_size / compressed_size

    with open(compressed_file, 'rb') as f3:
        compressed_data = f3.read()

    de_data = lzw_decode(compressed_data)
    with open(decompressed_file, 'wb') as output_file:
        output_file.write(de_data)

    is_match = orig_data == de_data
    print(f"Исходный размер: {orig_size}")
    print(f"Размер после сжатия: {compressed_size}")
    print(f"Коэффициент сжатия: {ratio:.3f}")
    print(f"Декодированные данные правильные: {is_match}")

compress_and_decompress(input_file, compressed_file, decompressed_file)
