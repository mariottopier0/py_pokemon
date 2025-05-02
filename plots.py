def plot_random_mode(results:dict, N_games:int, N_battles:int) :
    """
    Plot the results of the random mode.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    import seaborn as sns
    import pandas as pd
    import os

    # Set the style of seaborn
    sns.set_theme(style="whitegrid")

    # Create a directory for the plots if it doesn't exist
    if not os.path.exists("plots") :
        os.makedirs("plots")

    # Create a dataframe for the results
    df = pd.DataFrame(results)
    
    # Plot the number of battles won and lost
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot the number of battles won and lost
    df["victory"].plot(kind="bar", ax=ax, color="green", label="Victory")
    df["losses"].plot(kind="bar", ax=ax, color="red", label="Losses")
    
    # Set the title and labels