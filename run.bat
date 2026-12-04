@echo off
python src/assembler.py tests/test_spec.asm out_spec.bin --test
python src/assembler.py tests/test_vector_abs.asm out_vec.bin
python src/interpreter.py out_vec.bin dump_vec.csv 500:505
type dump_vec.csv