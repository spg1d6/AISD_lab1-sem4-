def lzss_encode(data, window_size=1024, lookahead_buffer_size=16):
    compressed = bytearray()
    pos = 0

    index = {}  # байт -> список позиций

    while pos < len(data):
        window_start = max(0, pos - window_size)
        lookahead_end = min(pos + lookahead_buffer_size, len(data))

        best_length = 0
        best_offset = 0

        b = data[pos]
        candidates = index.get(b, [])

        # ограничиваем кандидатов (очень важно!)
        for i in reversed(candidates[-32:]):
            if i < window_start:
                continue

            length = 0
            max_len = min(lookahead_end - pos, pos - i)

            while length < max_len and data[i + length] == data[pos + length]:
                length += 1

            if length > best_length:
                best_length = length
                best_offset = pos - i

            if best_length == lookahead_buffer_size:
                break

        index.setdefault(b, []).append(pos)

        if best_length >= 3:
            compressed.append(1)
            compressed.extend(best_offset.to_bytes(2, 'big'))
            compressed.extend(best_length.to_bytes(2, 'big'))
            pos += best_length
        else:
            compressed.append(0)
            compressed.append(b)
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
    if number == 1: return "enwik7.txt", "lzssha_enwik7_encoded.txt", "lzssha_enwik7_decoded.txt"
    if number == 2: return "метро.txt", "lzssha_метро_encoded.txt", "lzssha_метро_decoded.txt"
    if number == 3: return "SafeMain.exe", "lzssha_exe_encoded.txt", "lzssha_exe_decoded.txt"
    if number == 4: return "blackW.bmp", "lzssha_ЧБ_encoded.txt", "lzssha_ЧБ_decoded.txt"
    if number == 5: return "Серый.bmp", "lzssha_СЕРОЕ_encoded.txt", "lzssha_СЕРОЕ_decoded.txt"
    if number == 6: return "Цвет.bmp", "lzssha_ЦВЕТ_encoded.txt", "lzssha_ЦВЕТ_decoded.txt"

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

def compress_and_decompress(input_file_path, compressed_file_path, decompressed_file_path):
    with open(input_file_path, 'rb') as file:
        original_data = file.read()

    en_data1= lzss_encode(original_data)
    en_data2, t, p = huffman_encode(en_data1)

    with open(compressed_file_path, 'wb') as file:
        file.write(en_data2)
    with open(compressed_file_path, 'rb') as file:
        read_compressed_data = file.read()

    de_data1 = huffman_decode(read_compressed_data,t,p)
    de_data2 = lzss_decode(de_data1)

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
    print(f"Размер после декодирования: {len(de_data2)}")

compress_and_decompress(input_file, compressed_file, decompressed_file)
