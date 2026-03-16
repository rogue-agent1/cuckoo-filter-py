#!/usr/bin/env python3
"""Cuckoo filter — supports delete unlike Bloom."""
import hashlib, random, sys

class CuckooFilter:
    def __init__(self, capacity=1024, bucket_size=4, fp_size=2, max_kicks=500):
        self.cap = capacity; self.bs = bucket_size; self.fps = fp_size; self.mk = max_kicks
        self.buckets = [[] for _ in range(capacity)]
    def _fp(self, item):
        return hashlib.sha256(item.encode()).digest()[:self.fps]
    def _h1(self, item):
        return int(hashlib.md5(item.encode()).hexdigest(), 16) % self.cap
    def _h2(self, i, fp):
        return (i ^ int(hashlib.md5(fp).hexdigest(), 16)) % self.cap
    def insert(self, item):
        fp = self._fp(item); i1 = self._h1(item); i2 = self._h2(i1, fp)
        for i in (i1, i2):
            if len(self.buckets[i]) < self.bs: self.buckets[i].append(fp); return True
        i = random.choice([i1, i2])
        for _ in range(self.mk):
            j = random.randrange(len(self.buckets[i]))
            fp, self.buckets[i][j] = self.buckets[i][j], fp
            i = self._h2(i, fp)
            if len(self.buckets[i]) < self.bs: self.buckets[i].append(fp); return True
        return False
    def __contains__(self, item):
        fp = self._fp(item); i1 = self._h1(item)
        return fp in self.buckets[i1] or fp in self.buckets[self._h2(i1, fp)]
    def delete(self, item):
        fp = self._fp(item); i1 = self._h1(item)
        for i in (i1, self._h2(i1, fp)):
            if fp in self.buckets[i]: self.buckets[i].remove(fp); return True
        return False

if __name__ == "__main__":
    cf = CuckooFilter()
    for a in sys.argv[1:] or ["apple","banana","cherry"]: cf.insert(a)
    for a in sys.argv[1:] or ["apple","banana","grape"]: print(f"{a}: {'yes' if a in cf else 'no'}")
