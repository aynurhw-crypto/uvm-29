"""Assembler for Educational Virtual Machine (Variant 29)."""

import argparse

OP_LOAD_CONST = 12
OP_READ_MEM = 9
OP_WRITE_MEM = 10
OP_ABS = 7

MNEMONIC_MAP = {
    "LOAD_CONST": OP_LOAD_CONST,
    "READ_MEM": OP_READ_MEM,
    "WRITE_MEM": OP_WRITE_MEM,
    "ABS": OP_ABS,
}

CMD_SIZE = 5
MASK_24 = 0xFFFFFF
EXPECTED_PARTS = 2
SHIFT_B = 4
SHIFT_C_LOAD = 28
SHIFT_C_MEM = 9
SHIFT_C_ABS = 16


def parse_line(line):
    """Parse a single assembly line into an intermediate dictionary."""
    clean = line.split(";")[0].strip()
    if not clean:
        return None
    parts = clean.split(None, 1)
    if len(parts) != EXPECTED_PARTS:
        raise ValueError(f"Invalid syntax: {line}")
    mnemonic = parts[0].upper()
    if mnemonic not in MNEMONIC_MAP:
        raise ValueError(f"Unknown command: {mnemonic}")
    args = [int(x.strip()) for x in parts[1].split(",")]
    if len(args) != EXPECTED_PARTS:
        raise ValueError(f"Expected 2 arguments: {line}")
    return {"A": MNEMONIC_MAP[mnemonic], "B": args[0], "C": args[1]}


def encode_command(cmd):
    """Encode an intermediate command into 5 little-endian bytes."""
    op_a = cmd["A"]
    val_b = cmd["B"]
    val_c = cmd["C"]
    if op_a == OP_LOAD_CONST:
        word = op_a | ((val_b & MASK_24) << SHIFT_B) | (val_c << SHIFT_C_LOAD)
    elif op_a in (OP_READ_MEM, OP_WRITE_MEM):
        word = op_a | (val_b << SHIFT_B) | (val_c << SHIFT_C_MEM)
    elif op_a == OP_ABS:
        word = op_a | (val_b << SHIFT_B) | (val_c << SHIFT_C_ABS)
    else:
        raise ValueError(f"Unsupported opcode: {op_a}")
    return word.to_bytes(CMD_SIZE, byteorder="little")


def assemble(input_path, output_path, test_mode):
    """Read source file, assemble commands, and write binary output."""
    with open(input_path, "r", encoding="utf-8") as src_file:
        lines = src_file.readlines()
    ir_list = []
    for line in lines:
        parsed = parse_line(line)
        if parsed is not None:
            ir_list.append(parsed)
    binary_data = bytearray()
    for cmd in ir_list:
        encoded = encode_command(cmd)
        binary_data.extend(encoded)
        if test_mode:
            hex_str = ", ".join(f"0x{b:02X}" for b in encoded)
            print(f"A={cmd['A']}, B={cmd['B']}, C={cmd['C']} -> {hex_str}")
    with open(output_path, "wb") as out_file:
        out_file.write(binary_data)
    print(f"Assembled commands: {len(ir_list)}")


def main():
    """Parse CLI arguments and run the assembler."""
    parser = argparse.ArgumentParser(description="UVM Variant 29 Assembler")
    parser.add_argument("input_file", help="Path to source .asm file")
    parser.add_argument("output_file", help="Path to output .bin file")
    parser.add_argument("--test", action="store_true", help="Enable test mode")
    args = parser.parse_args()
    assemble(args.input_file, args.output_file, args.test)


if __name__ == "__main__":
    main()
    