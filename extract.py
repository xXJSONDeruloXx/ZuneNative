"""Make the two inputs for probe.c from locally supplied firmware only."""
from pathlib import Path
from hashlib import sha256
import struct
import sys


def extract(path, expected, output, codehash):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError('Unexpected firmware revision')
    start, size = struct.unpack_from('<II', data, 7)
    raw = bytearray(size)
    offset = 15
    while offset < len(data):
        addr, length, checksum = struct.unpack_from('<III', data, offset)
        offset += 12
        if not addr:
            break
        block = data[offset:offset+length]
        if not start <= addr <= start+size-length or sum(block) != checksum:
            raise ValueError('Invalid CE BIN section')
        raw[addr-start:addr-start+length] = block
        offset += length
    toc, pos = struct.unpack_from('<II', raw, 68)
    base = toc-pos
    count = struct.unpack_from('<I', raw, pos+16)[0]
    for n in range(count):
        name, e32, o32 = struct.unpack_from('<III', raw, pos+84+32*n+16)
        if raw[name-base:name-base+12].lower() != b'coredll.dll\0':
            continue
        length, addr = struct.unpack_from('<II', raw, o32-base+8)
        code = raw[addr-base:addr-base+length]
        if sha256(code).hexdigest() != codehash:
            raise ValueError('Unexpected code section')
        Path('out').mkdir(exist_ok=True)
        Path('out', output).write_bytes(code)
        return
    raise ValueError('No coredll')


if __name__ == '__main__':
    extract(sys.argv[1], '81951eaf10feb868e2f2818aea64d15f0b2b6484458454c2655efd0668c13a11',
            'classic.text','8305fd92e6e5c3a2a6da04dcfe172662448030a119b74d7229e6cd59be60a6bc')
    extract(sys.argv[2], '43b4efcc5718e123d929873f3951e6500564c0733e422d8ec7bfad4d39dc2963',
            'hd.text','da61eb76bddffb5b26976b144d59fbacd959d0e65e1061d0dd3c2b7f1a15a114')
