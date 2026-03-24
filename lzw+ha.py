import os
def lzw_encode(data: bytes) -> bytes:
    dictionary = {(None, i): i for i in range(256)}
    dict_size = 256

    result = []
    prefix = None

    for byte in data:
        key = (prefix, byte)
        if key in dictionary:
            prefix = dictionary[key]
        else:
            result.append(prefix)
            dictionary[key] = dict_size
            dict_size += 1
            prefix = dictionary[(None, byte)]

    if prefix is not None:
        result.append(prefix)

    # Быстрое преобразование в bytes
    return b''.join(code.to_bytes(4, 'big') for code in result)

def lzw_decode(compressed_data: bytes) -> bytes:
    if not compressed_data:
        return b""

    dictionary = {i: bytes([i]) for i in range(256)}
    dict_size = 256

    result = bytearray()

    i = 0
    prev_code = int.from_bytes(compressed_data[i:i+4], 'big')
    i += 4

    prev_string = dictionary[prev_code]
    result.extend(prev_string)

    while i < len(compressed_data):
        code = int.from_bytes(compressed_data[i:i+4], 'big')
        i += 4

        if code in dictionary:
            entry = dictionary[code]
        elif code == dict_size:
            entry = prev_string + prev_string[:1]
        else:
            raise ValueError("Ошибка декодирования LZW")

        result.extend(entry)

        dictionary[dict_size] = prev_string + entry[:1]
        dict_size += 1

        prev_string = entry

    return bytes(result)
class HuffmanNode:
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right
    def __lt__(self, other):
        return self.freq < other.freq
def build_frequency_map(data):
    freq_map = {}
    for byte in data:
        freq_map[byte] = freq_map.get(byte, 0) + 1
    return freq_map
def build_huffman_tree(freq_map):
    nodes = [HuffmanNode(char=char, freq=freq) for char, freq in freq_map.items()]
    while len(nodes) > 1:
        nodes.sort(key=lambda x: x.freq)
        left = nodes.pop(0)
        right = nodes.pop(0)
        merged = HuffmanNode(freq=left.freq + right.freq, left=left, right=right)
        nodes.append(merged)
    return nodes[0]
def build_code_table(root, code="", code_table=None):
    if code_table is None:
        code_table = {}
    if root is not None:
        if root.char is not None:
            code_table[root.char] = code
        build_code_table(root.left, code + "0", code_table)
        build_code_table(root.right, code + "1", code_table)

    return code_table
def huffman_encode(data):
    if not data:
        return b"", {}, 0
    freq_map = build_frequency_map(data)
    root = build_huffman_tree(freq_map)
    code_table = build_code_table(root)
    encoded_bits = "".join(code_table[byte] for byte in data)
    padding = (8 - len(encoded_bits) % 8)
    encoded_bits += "0" * padding
    encoded_bytes = bytearray()
    for i in range(0, len(encoded_bits), 8):
        byte = encoded_bits[i:i + 8]
        encoded_bytes.append(int(byte, 2))

    return bytes(encoded_bytes), code_table, padding
def huffman_decode(encoded_data, code_table, padding):
    if not encoded_data:
        return b""
    encoded_bits = "".join(f"{byte:08b}" for byte in encoded_data)
    encoded_bits = encoded_bits[:-padding] if padding > 0 else encoded_bits
    reverse_code_table = {code: char for char, code in code_table.items()}
    decoded_data = bytearray()
    current_code = ""
    for bit in encoded_bits:
        current_code += bit
        if current_code in reverse_code_table:
            decoded_data.append(reverse_code_table[current_code])
            current_code = ""
    return bytes(decoded_data)

def files():
    print('Выберете файл для сжатия\n1 - enwik7\n2 - текст на русском\n3 - exe файл\n4 - чб изображение\n5 - изображение в серых оттенках\n6 - цветное изображение')
    print(f'Ваш выбор: ')
    number = int(input())
    if number == 1: return "enwik7.txt", "lzwha_enwik7_encoded.txt", "lzwha_enwik7_decoded.txt"
    if number == 2: return "метро.txt", "lzwha_метро_encoded.txt", "lzwha_метро_decoded.txt"
    if number == 3: return "SafeMain.exe", "lzwha_exe_encoded.txt", "lzwha_exe_decoded.txt"
    if number == 4: return "blackW.bmp", "lzwha_ЧБ_encoded.txt", "lzwha_ЧБ_decoded.txt"
    if number == 5: return "Серый.bmp", "lzwha_СЕРОЕ_encoded.txt", "lzwha_СЕРОЕ_decoded.txt"
    if number == 6: return "Цвет.bmp", "lzwha_ЦВЕТ_encoded.txt", "lzwha_ЦВЕТ_decoded.txt"

file_1, file_2, file_3 = files()

def get_file_path(base_path, file_name, file_extension=""):
    return f"{base_path}\\{file_name}"


base_path = r"C:\файлылаб"
file_name1 = file_1
full_path1 = get_file_path(base_path, file_name1)
file_name2 = file_2
full_path2 = get_file_path(base_path, file_name2)
file_name3 = file_3
full_path3 = get_file_path(base_path, file_name3)

input_file = full_path1
compressed_file = full_path2
decompressed_file = full_path3

def compress_and_decompress(input_file_path, compressed_file_path, decompressed_file_path):
    with open(input_file_path, 'rb') as file:
        original_data = file.read()
    en_data1 = lzw_encode(original_data)
    en_data2,t,p = huffman_encode(en_data1)
    with open(compressed_file_path, 'wb') as file:
        file.write(en_data2)
    with open(compressed_file_path, 'rb') as file:
        read_compressed_data = file.read()
    de_data1 = huffman_decode(read_compressed_data,t,p)
    de_data2 = lzw_decode(de_data1)
    with open(decompressed_file_path, 'wb') as file:
        file.write(de_data2)
    original_size = len(original_data)
    compressed_size = len(en_data2)
    compression_ratio = original_size / compressed_size if compressed_size != 0 else 0
    is_match = original_data == de_data2

    print(f"Исходный размер: {original_size}")
    print(f"Размер после сжатия: {compressed_size}")
    print(f"Коэффициент сжатия: {compression_ratio:.3f}")
    print(f"Декодированные данные правильные: {is_match}")

compress_and_decompress(input_file, compressed_file, decompressed_file)
