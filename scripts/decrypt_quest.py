import array
import argparse
import hashlib


class QuestCipher:
    _mhp2g_key_default = (0xff9d, 0xffa9, 0xffc7, 0xfff1)
    _mhp2g_key_modifier = (0x1709, 0x3df3, 0x747b, 0xb381)
    _mhp2g_na_hash_salt = b'Vd6gh8F30wA86Ex5'
    _mhp2g_jp_hash_salt = b'37wyS2Jfc3x5w9oG'

    def __init__(self, version):
        self._key = [0, 0, 0, 0]
        self._key_default = self._mhp2g_key_default
        self._key_modifier = self._mhp2g_key_modifier
        if version == 'NA':
            self._hash_salt = self._mhp2g_na_hash_salt
        elif version == 'JP':
            self._hash_salt = self._mhp2g_jp_hash_salt
        else:
            raise ValueError('Invalid game version selected: ', version)

    def _init_key(self, seed, num):
        self._key[num] = seed
        if self._key[num] == 0:
            self._key[num] = self._key_default[num]

    def _next_key(self, num):
        self._key[num] *= self._key_modifier[num]
        self._key[num] %= self._key_default[num]
        return self._key[num]

    def csum(self, buff):
        return sum(bytearray(buff)) & 0xffff

    def decrypt(self, buff):
        buff = array.array('H', buff)   # 'H' indicates uint, minimum 2 bytes

        # get the XOR cipher seeds from the start of the data
        for i in range(4):
            self._init_key(buff.pop(0), i)

        # apply an XOR cipher to the data using a new key every 2 bytes
        for i in range(len(buff)):
            buff[i] ^= self._next_key(i % 4)

        buff = buff.tobytes()
        size = array.array('I', buff[:4])[0]
        md = buff[4:24]
        buff = buff[24:]
        buff = buff[:size]

        if size == len(buff):
            print("sizes match!")
        else:
            print("sizes don't match :(")

        if md == hashlib.sha1(buff + self._hash_salt).digest():
            print("checksums match!")
        else:
            print("checksums don't match :(")

        return buff

    def decrypt_file(self, quest_file, out_file):
        with open(quest_file, 'rb') as quest, open(out_file, 'wb') as out:
            buff = quest.read()
            out.write(self.decrypt(buff))
            return self.csum(buff)


parser = argparse.ArgumentParser()
parser.add_argument('version')
parser.add_argument('inputfile')
parser.add_argument('outputfile')
args = parser.parse_args()

print('input file: ', args.inputfile)
print('output file: ', args.outputfile)

qc = QuestCipher(args.version)
csum = qc.decrypt_file(args.inputfile, args.outputfile)
print('csum: ', csum)
