from flask import Flask, request, jsonify
import time, hashlib
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

app = Flask(__name__)

# Modèle IA simple pour prédire si on ajuste la difficulté
model = Sequential([
    Dense(8, input_shape=(1,), activation='relu'),
    Dense(4, activation='relu'),
    Dense(1, activation='sigmoid')
])
model.compile(optimizer='adam', loss='binary_crossentropy')
trained_times = []
trained_labels = []

def compute_hash(index, timestamp, data, previous_hash, nonce):
    block_string = f"{index}{timestamp}{data}{previous_hash}{nonce}"
    return hashlib.sha256(block_string.encode()).hexdigest()

@app.route('/mine', methods=['POST'])
def mine_block():
    content = request.json
    data = content.get('data', '')
    difficulty = content.get('difficulty', 2)

    index = int(time.time())
    previous_hash = '0' * 64
    nonce = 0
    start_time = time.time()

    while True:
        hash_attempt = compute_hash(index, start_time, data, previous_hash, nonce)
        if hash_attempt.startswith('0' * difficulty):
            break
        nonce += 1

    time_taken = time.time() - start_time
    outcome = 1 if time_taken < 3 else 0

    # Mise à jour du modèle
    trained_times.append([time_taken])
    trained_labels.append([outcome])
    if len(trained_times) > 5:
        X = np.array(trained_times[-100:])
        y = np.array(trained_labels[-100:])
        model.fit(X, y, epochs=3, verbose=0)

    # Prédiction de l’IA
    prediction = model.predict(np.array([[time_taken]]), verbose=0)[0][0]
    ia_decision = 1 if prediction > 0.5 else 0
    new_difficulty = difficulty + 1 if ia_decision == 1 else max(1, difficulty - 1)

    block = {
        'index': index,
        'timestamp': start_time,
        'data': data,
        'hash': hash_attempt[:10],
        'timeTaken': round(time_taken, 2)
    }

    return jsonify(block=block, newDifficulty=new_difficulty, iaDecision=ia_decision)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
