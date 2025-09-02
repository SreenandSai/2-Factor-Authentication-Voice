import librosa
import numpy as np
import base64
import io
from scipy.spatial.distance import cdist
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import json

def extract_mfcc(audio_path):
    y, sr = librosa.load(audio_path, sr=16000)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    return mfcc.T

def dtw_distance(mfcc1, mfcc2):
    D = cdist(mfcc1, mfcc2, metric='euclidean')
    acc_cost = np.zeros(D.shape)
    acc_cost[0, 0] = D[0, 0]

    for i in range(1, D.shape[0]):
        acc_cost[i, 0] = D[i, 0] + acc_cost[i-1, 0]
    for j in range(1, D.shape[1]):
        acc_cost[0, j] = D[0, j] + acc_cost[0, j-1]

    for i in range(1, D.shape[0]):
        for j in range(1, D.shape[1]):
            acc_cost[i, j] = D[i, j] + min(acc_cost[i-1, j], acc_cost[i, j-1], acc_cost[i-1, j-1])

    return acc_cost[-1, -1]

# AES helpers
def pad(data): return data + b" " * (16 - len(data) % 16)
def encrypt_data(data, key):
    cipher = AES.new(pad(key.encode())[:16], AES.MODE_EAX)
    ciphertext, tag = cipher.encrypt_and_digest(data.encode())
    return base64.b64encode(cipher.nonce + tag + ciphertext).decode()

def decrypt_data(encrypted_data, key):
    raw = base64.b64decode(encrypted_data)
    nonce, tag, ciphertext = raw[:16], raw[16:32], raw[32:]
    cipher = AES.new(pad(key.encode())[:16], AES.MODE_EAX, nonce)
    return cipher.decrypt_and_verify(ciphertext, tag).decode()
