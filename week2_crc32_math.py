"""
Week 2: Binary Representation, XOR and Manual 32-Bit CRC Implementation
Product 2 (Group II): USB Backup Verification Utility
-------------------------------------------------------------------
Implements CRC 32-Bit (IEEE 802.3 Standard) strictly from first principles
using bitwise modulo-2 (XOR) binary long division -- no built-in CRC library
is used here.

Standard IEEE 802.3 32-Bit Polynomial:
  G(x) = x^32 + x^26 + x^23 + x^22 + x^16 + x^12 + x^11 + x^10 + x^8 + x^7 + x^5 + x^4 + x^2 + x + 1
Divisor (33 bits):
  100000100110000010001110110110111 (Hex: 0x104C11DB7)
"""

# Standard 33-bit Divisor for IEEE 802.3 CRC-32
CRC32_GENERATOR = "100000100110000010001110110110111"


def xor_divide(dividend_bits: str, generator: str = CRC32_GENERATOR) -> str:
    """
    Performs modulo-2 (XOR) division of dividend_bits by generator (degree 32).
    Returns the exact 32-bit remainder (CRC value).
    """
    gen_len = len(generator)
    remainder = list(dividend_bits)

    for i in range(len(dividend_bits) - gen_len + 1):
        if remainder[i] == '1':
            for j in range(gen_len):
                remainder[i + j] = str(int(remainder[i + j]) ^ int(generator[j]))

    crc_32 = ''.join(remainder[-(gen_len - 1):])
    return crc_32


def compute_crc32_bits(dataword: str, generator: str = CRC32_GENERATOR) -> dict:
    """
    Sender side: append 32 zeros to the dataword, divide by the 33-bit generator,
    and attach the 32-bit remainder to form the transmitted codeword.
    """
    degree = len(generator) - 1
    augmented = dataword + '0' * degree
    crc = xor_divide(augmented, generator)
    codeword = dataword + crc
    hex_crc = format(int(crc, 2), "08X") if crc else "00000000"
    return {
        "dataword": dataword,
        "generator": generator,
        "augmented_dividend": augmented,
        "crc_bits": crc,
        "hex_crc": hex_crc,
        "codeword": codeword,
    }


def verify_crc32_bits(codeword: str, generator: str = CRC32_GENERATOR) -> dict:
    """
    Receiver side: divide the received codeword by the 33-bit generator.
    A zero remainder (syndrome = 32 zeros) means the codeword is valid;
    a non-zero remainder means an error was detected.
    """
    syndrome = xor_divide(codeword, generator)
    is_valid = int(syndrome, 2) == 0
    hex_syndrome = format(int(syndrome, 2), "08X") if syndrome else "00000000"
    return {
        "codeword": codeword,
        "generator": generator,
        "syndrome_bits": syndrome,
        "hex_syndrome": hex_syndrome,
        "valid": is_valid
    }


def text_to_binary(text: str) -> str:
    """Converts text to an 8-bit-per-character binary bitstring."""
    return ''.join(format(ord(ch), '08b') for ch in text)


def flip_bit(bitstring: str, position: int) -> str:
    """Simulates physical bus interference or NAND bit rot by inverting bit at `position`."""
    bits = list(bitstring)
    bits[position] = '1' if bits[position] == '0' else '0'
    return ''.join(bits)


if __name__ == "__main__":
    print("=" * 80)
    print("FIRST-PRINCIPLES 32-BIT CRC (IEEE 802.3) MODULO-2 DIVISION")
    print("=" * 80)
    print(f"Generator Polynomial Divisor (33 bits): {CRC32_GENERATOR}")
    print(f"Polynomial Degree (k)                  : 32 bits\n")

    # Part 1: Binary Frame
    print(">> TEST 1: Binary Dataword Frame (20 bits)")
    sample_data = "11010110110010101101"
    sender_res = compute_crc32_bits(sample_data)
    print(f"  Dataword               : {sender_res['dataword']}")
    print(f"  Augmented (+32 zeros)  : {sender_res['augmented_dividend']}")
    print(f"  Calculated 32-Bit CRC  : {sender_res['crc_bits']} (Hex: 0x{sender_res['hex_crc']})")
    print(f"  Transmitted Codeword   : {sender_res['codeword']}")

    print("\n>> VERIFICATION 1: Intact Codeword (Clean USB Copy)")
    clean_check = verify_crc32_bits(sender_res['codeword'])
    print(f"  Receiver 32-Bit Syndrome: {clean_check['syndrome_bits']} (Hex: 0x{clean_check['hex_syndrome']})")
    print(f"  Verdict                 : {'VALID (Zero Syndrome)' if clean_check['valid'] else 'ERROR DETECTED'}")

    print("\n>> VERIFICATION 2: Single-Bit Corruption (Bit Rot at index 3)")
    corrupted_1 = flip_bit(sender_res['codeword'], 3)
    bad_check_1 = verify_crc32_bits(corrupted_1)
    print(f"  Receiver 32-Bit Syndrome: {bad_check_1['syndrome_bits']} (Hex: 0x{bad_check_1['hex_syndrome']})")
    print(f"  Verdict                 : {'VALID' if bad_check_1['valid'] else 'ERROR DETECTED (Non-zero Syndrome)'}")

    print("\n>> VERIFICATION 3: 2-Bit Burst Error (Bus Line Glitch at idx 2 and 8)")
    corrupted_2 = flip_bit(flip_bit(sender_res['codeword'], 2), 8)
    bad_check_2 = verify_crc32_bits(corrupted_2)
    print(f"  Receiver 32-Bit Syndrome: {bad_check_2['syndrome_bits']} (Hex: 0x{bad_check_2['hex_syndrome']})")
    print(f"  Verdict                 : {'VALID' if bad_check_2['valid'] else 'ERROR DETECTED (Non-zero Syndrome)'}")

    # Part 2: Text "HELLO"
    print("\n" + "=" * 80)
    print(">> TEST 2: Academic Text String \"HELLO\" to 32-Bit CRC Codeword")
    text_data = "HELLO"
    bin_text = text_to_binary(text_data)
    print(f"  Source String          : \"{text_data}\"")
    print(f"  Binary Stream (40 bits): {bin_text}")
    text_res = compute_crc32_bits(bin_text)
    print(f"  Calculated 32-Bit CRC  : {text_res['crc_bits']} (Hex: 0x{text_res['hex_crc']})")
    v_text = verify_crc32_bits(text_res['codeword'])
    print(f"  Receiver Verification  : {'VALID' if v_text['valid'] else 'ERROR DETECTED'}")
    print("=" * 80)
