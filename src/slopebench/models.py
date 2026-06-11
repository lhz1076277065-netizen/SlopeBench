from sklearn.ensemble import RandomForestRegressor

def make_demo_model(random_state: int = 2026):
    return RandomForestRegressor(n_estimators=20, random_state=random_state)
