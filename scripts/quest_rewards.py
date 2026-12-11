import argparse

rewards_pointer_loc = 0x0C

parser = argparse.ArgumentParser()
parser.add_argument('infile')
args = parser.parse_args()

with open(args.infile, 'rb') as quest:
    quest.seek(rewards_pointer_loc)
    rewards_pointer = int.from_bytes(quest.read(4), byteorder="little", signed=False)
    quest.seek(rewards_pointer, 0)

    unknown1 = int.from_bytes(quest.read(4), byteorder="little", signed=False)
    if unknown1 != 0x05008000:
        raise ValueError('wrong value at rewards pointer: ', unknown1)
    block_pointers = []
    while True:
        block = int.from_bytes(quest.read(4), byteorder="little", signed=False)
        block_pointers.append(block)
        another_one = int.from_bytes(quest.read(4), byteorder="little", signed=False)
        if another_one == 0xffff:
            break
        elif another_one != 1:
            raise ValueError('unexpected value in rewards block pointers: ', another_one)
    rewards_table = []
    for block in block_pointers:
        quest.seek(block, 0)
        reward = []
        while True:
            chance = int.from_bytes(quest.read(2), byteorder='little', signed=False)
            if chance == 0xffff:
                break
            itemId = int.from_bytes(quest.read(2), byteorder='little', signed=False)
            number = int.from_bytes(quest.read(2), byteorder='little', signed=False)
            reward.append([chance, itemId, number])
        rewards_table.append(reward)

    for idx, block in enumerate(rewards_table):
        print('block #: ', idx)
        for reward in block:
            print(reward)
