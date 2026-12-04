"""Interpreter for Educational Virtual Machine (Variant 29)."""

import argparse
import csv

OP_LOAD_CONST = 12
OP_READ_MEM = 9
OP_WRITE_MEM = 10
OP_ABS = 7

CMD_SIZE = 5
MEM_SIZE = 4096
REG_COUNT = 32
MASK_4 = 0xF
MASK_5 = 0x1F
MASK_12 = 0xFFF
MASK_24 = 0xFFFFFF
SIGN_BIT_24 = 1 << 23
FULL_24 = 1 << 24


def sign_extend_24(value):
    """Convert 24-bit unsigned integer to signed Python integer."""
    if value & SIGN_BIT_24:
        return value - FULL_24
    return value


def decode_command(raw_bytes):
    """Decode 5 little-endian bytes into an instruction dictionary."""
    word = int.from_bytes(raw_bytes, byteorder="little")
    op_a = word & MASK_4
    if op_a == OP_LOAD_CONST:
        val_b = sign_extend_24((word >> 4) & MASK_24)
        val_c = (word >> 28) & MASK_5
    elif op_a in (OP_READ_MEM, OP_WRITE_MEM):
        val_b = (word >> 4) & MASK_5
        val_c = (word >> 9) & MASK_12
    elif op_a == OP_ABS:
        val_b = (word >> 4) & MASK_12
        val_c = (word >> 16) & MASK_12
    else:
        raise ValueError(f"Unknown opcode in binary: {op_a}")
    return {"A": op_a, "B": val_b, "C": val_c}


def execute_program(binary_path):
    """Load binary into unified memory and execute all commands."""
    with open(binary_path, "rb") as bin_file:
        code_bytes = bin_file.read()
    memory = [0] * MEM_SIZE
    registers = [0] * REG_COUNT
    for idx, byte_val in enumerate(code_bytes):
        memory[idx] = byte_val
    pc = 0
    code_len = len(code_bytes)
    while pc < code_len:
        chunk = bytes(memory[pc:pc + CMD_SIZE])
        cmd = decode_command(chunk)
        op_a, val_b, val_c = cmd["A"], cmd["B"], cmd["C"]
        if op_a == OP_LOAD_CONST:
            registers[val_c] = val_b
        elif op_a == OP_READ_MEM:
            registers[val_b] = memory[val_c]
        elif op_a == OP_WRITE_MEM:
            memory[val_c] = registers[val_b]
        elif op_a == OP_ABS:
            memory[val_b] = abs(memory[val_c])
        pc += CMD_SIZE
    return memory


def save_dump(memory, dump_path, start_addr, end_addr):
    """Save specified memory range to a CSV file."""
    with open(dump_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["address", "value"])
        for addr in range(start_addr, end_addr + 1):
            writer.writerow([addr, memory[addr]])


def main():
    """Parse CLI arguments and run the interpreter."""
    parser = argparse.ArgumentParser(description="UVM Variant 29 Interpreter")
    parser.add_argument("binary_file", help="Path to assembled .bin file")
    parser.add_argument("dump_file", help="Path to output CSV memory dump")
    parser.add_argument("mem_range", help="Memory range as start:end")
    args = parser.parse_args()
    start_str, end_str = args.mem_range.split(":")
    memory = execute_program(args.binary_file)
    save_dump(memory, args.dump_file, int(start_str), int(end_str))


if __name__ == "__main__":
    main()