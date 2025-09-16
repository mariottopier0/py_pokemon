import os
import pickle
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer, MinMaxScaler
from sklearn.ensemble import RandomForestClassifier

from basics import Pokemon

class ProfOak() :
    def __init__(self) :
        with open(os.path.join("model_fit", "model.pkl"), "rb") as f :
            self.model = pickle.load(f)
        with open(os.path.join("model_fit", "mlb_encoder.pkl"), "rb") as f :
            self.mlb_encoder = pickle.load(f)
        with open(os.path.join("model_fit", "min_max_scaler.pkl"), "rb") as f :
            self.min_max_scaler = pickle.load(f)
    
    def suggestion(self, pokemon:Pokemon, opponent:Pokemon) :
        # Input features - encode types
        pokemon_types_encoded = self.mlb_encoder.transform([pokemon.types])
        opponent_types_encoded = self.mlb_encoder.transform([opponent.types])
        
        # Prepare stats in the same format as training
        pokemon_stats = np.array([pokemon.acting_stats['hp'], pokemon.acting_stats['attack'], 
                                 pokemon.acting_stats['defense'], pokemon.acting_stats['special'], 
                                 pokemon.acting_stats['speed']])
        opponent_stats = np.array([opponent.acting_stats['hp'], opponent.acting_stats['attack'], 
                                  opponent.acting_stats['defense'], opponent.acting_stats['special'], 
                                  opponent.acting_stats['speed']])
        combined_stats = np.hstack([pokemon_stats, opponent_stats]).reshape(1, -1)
        scaled_stats = self.min_max_scaler.transform(combined_stats)
        pokemon_stats_scaled = scaled_stats[:, :5]
        opponent_stats_scaled = scaled_stats[:, 5:]
        
        # Combine all features in the same order as training
        feature_vector = np.hstack([pokemon_types_encoded.flatten(), pokemon_stats_scaled.flatten(),
                                   opponent_types_encoded.flatten(), opponent_stats_scaled.flatten()]).reshape(1, -1)
        
        # Predict
        prediction = self.model.predict(feature_vector)[0]
        return prediction

if __name__ == "__main__" :
    prof_oak = ProfOak()
    pikachu = Pokemon(25, 50)
    bulbasaur = Pokemon(1, 5)
    print(prof_oak.suggestion(pikachu, bulbasaur))