---
layout: post
title: "FitXAI Implementation - Building an Explainable AI (xAI) Workout Coach"
date: 2026-02-03 12:20:00 -0800
category: "AI/ML"
tags: ["Random Forest", "SHAP", "Streamlit", "Explainable AI", "Fitness Tech"]
image: /assets/blog-images/19.png
description: "I built FitXAI, a workout coach that actually tells you why it picked your plan- a multi-output Random Forest plus SHAP, and one chart that still isn't cooperating."
author: "William Golovlev"
redirect_from:
  - "/machine learning/2026/02/03/fitxai-implementation.html"
---

In my Random Forests post, we covered how a forest of decision trees votes on a prediction. Now I get to put that to work: **FitXAI** is a workout coach that gives you a personalized plan and shows you *why* it picked each part of it.

## The idea

Most fitness apps are black boxes. You type in your info, get a plan, and have no clue why it chose those exercises or that split. Why should you trust it then? FitXAI mixes three things to fix that:

- **Machine learning** for the recommendations (a Random Forest ensemble)
- **SHAP values** to show which inputs drove each recommendation
- **An LLM** to turn all that into plain-English coaching notes

## System architecture

### Core components

The key piece is the function that turns raw SHAP output into something a person can read:

```python
# Main prediction pipeline
def create_aggregated_explanation(shap_values, feature_names, input_transformed, target_idx=0):
    """Create aggregated SHAP explanation with human-readable features"""
    # Process multi-output SHAP values
    # Aggregate one-hot encoded features
    # Generate human-readable explanations
```

### Data schema

The model takes 8 inputs:

```python
FEATURE_COLS = [
    'height_cm',      # User height
    'physique_idx',   # Body type (-0.5 to 0.5)
    'exp_idx',        # Experience level (0.1 to 0.8)
    'joint_health',   # Joint health (1-10 scale)
    'stress_idx',     # Stress level (1-10 scale)
    'avail_min',      # Available workout time
    'equip_lvl',      # Equipment access (0-2)
    'goal_id'         # Primary goal (0-2)
]
```

A preprocessing pipeline scales the numeric columns, one-hot encodes the categorical ones, and does some feature engineering on top.

You'll notice with these steps as well as the code above, I had quite a bit of data processing to do. That's always a challenge with machine learning, but it's a necessary step. My tabular data did not have just one "target" like you may have seen in an online course or college. I had to create a multi-output Random Forest model that predicted 5 dimensions at once, breaking the inputs apart with the steps above, then aggregating the output to make it understandable to anyone reading. I'll probably go more into detail on this another time, perhaps with a video on my channel- but for now, let's move on to the forest itself.

## The Random Forest ensemble

### Multi-output architecture

Instead of a single-output classifier, FitXAI uses a **multi-output Random Forest** that predicts 5 dimensions at once... take this example:

```python
{
    'workout_split': 2,        # PPL, Full Body, or Upper/Lower
    'training_modality': 1,    # Machines, Calisthenics, or Weights
    'cardio_approach': 0,      # None, LISS, or HIIT
    'intensity_level': 1,      # Low, Medium, or High
    'rest_days': 2            # Number of rest days per week
}
```

Predicting them together keeps the plan **coherent**, since the outputs are learned jointly instead of by five separate models that might disagree with each other.

### Why a forest and not one tree

Compared to a single decision tree, the forest gives you less overfitting (thanks to bootstrap aggregation), built-in feature importance, better tolerance for outliers and noisy data, and training that parallelizes easily.

## Explainable AI implementation

### SHAP integration

The transparency comes from SHAP (SHapley Additive exPlanations), which shows how much each input pushed a recommendation one way or the other:

```python
# Create SHAP explanations for each prediction
explainer = shap.TreeExplainer(model.named_steps['classifier'])
shap_values = explainer.shap_values(input_transformed)

# Generate human-readable explanations
clean_exp, final_names, agg_vals, agg_data = create_aggregated_explanation(
    shap_values, transformed_names, current_transformed, target_idx
)
```

By the way, `'classifier'` is the Random Forest model itself.

### Aggregating one-hot features

One annoying thing about SHAP is that it scores each one-hot column separately, so "Equipment" shows up as three confusing features. So I group them back together, like I mentioned earlier:

```python
# Define feature groups for aggregation
ohe_groups = {
    "Equipment": {
        "features": [f for f in feature_names if "equip_lvl" in f],
        "labels": EQUIPMENT_LABELS
    },
    "Goal": {
        "features": [f for f in feature_names if "goal_id" in f],
        "labels": GOAL_LABELS
    }
}
```

That gives you explanations like "Equipment: Full Gym increases recommendation" instead of raw one-hot values.

For full transparency, I was not able to aggregate the one-hot encoded features for the second bar graph below the waterfall chart, but I was able to aggregate for the first one. It ain't easy!

## User interface

### Streamlit

The whole app is Streamlit, which made it quick to build and deploy:

```python
# Page configuration for optimal user experience
st.set_page_config(
    page_title="FitXAI Coach",
    layout="centered",
    initial_sidebar_state="expanded"
)
```

### Custom visualization

I created my own waterfall charts to replace the brittle built-in SHAP ones, which I personally did not have a taste for:

```python
def create_custom_waterfall_chart(feature_names, shap_values, data_values):
    """Create custom horizontal bar chart to replace brittle SHAP waterfall"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Sort features by absolute SHAP impact
    sorted_indices = np.argsort(np.abs(shap_values))[::-1]
    sorted_shap = np.asarray(shap_values)[sorted_indices]
    y_pos = np.arange(len(sorted_shap))
    
    # Create horizontal bars with color coding
    colors = ['#2ecc71' if v > 0 else '#e74c3c' for v in sorted_shap]
    bars = ax.barh(y_pos, sorted_shap, align='center', color=colors, alpha=0.8)
```

### Layers of explanation

Each result comes with the SHAP charts showing feature impact, an AI coach summary from the LLM, a weekly workout schedule with exercises, and a downloadable report.

## Technical challenges

### Multi-output SHAP

Handling SHAP values for a multi-output model was a big one, since the values come back as a list of arrays and it got confusing with all my mappings, targets, and features. This is the extraction that works:

```python
# Correct multi-output extraction
if isinstance(shap_values, list):
    vals = shap_values[target_idx][0]
else:
    vals = shap_values[0, :, target_idx]
```

### Input validation

Inputs are validated with Pydantic:

```python
class FitnessInput(BaseModel):
    height_cm: float
    physique_idx: float
    exp_idx: float
    
    @validator('height_cm')
    def validate_height(cls, v):
        if not 100 <= v <= 250:
            raise ValueError('Height must be between 100-250 cm')
        return v
```

### Caching

Streamlit's caching was a bit of a challenge to implement, but it works well since I could just use premade snippets I found online from other projects:

```python
@st.cache_resource
def load_model():
    """Cache model loading for performance"""
    return joblib.load('fitness_model.joblib')
```

## Deployment

### Hugging Face Spaces

The app runs on [Hugging Face Spaces](https://huggingface.co/spaces/william-ai-dev/fit-xai). Streamlit apps deploy there with basically no config, the Space is version-controlled, and it's easy to share.

### Data collection

The app saves anonymized inputs and predictions:

```python
def save_user_data(user_inputs, predictions):
    """Save user input data and predictions to CSV"""
    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), ...])
```

That data can be used to keep improving the model while keeping users anonymous.

## What I learned

The multi-output Random Forest gave coherent plans, the SHAP explanations make the recommendations easier to trust, Streamlit made prototyping and deployment fast, and aggregating the one-hot features made the whole thing readable.

What was hard:

1. **SHAP's built-in plots were brittle.** Solved with custom charts.
2. **Multi-output explanations.** Solved with careful indexing, but the 2nd chart still isn't aggregating!
3. **UI stability.** Solved with a lot of CSS.
4. **Data preprocessing.** Solved with a proper pipeline.

Down the road I'd like to add progress tracking over time, learning from user feedback, wearable integration, workout sharing, and better visualizations.

## Try it yourself

FitXAI is free at [https://huggingface.co/spaces/william-ai-dev/fit-xai](https://huggingface.co/spaces/william-ai-dev/fit-xai). Plug in your info and you'll get a plan, the explanation behind it, and a downloadable copy. The full source (training pipeline, SHAP integration, custom charts and Streamlit UI) is in the Space repository.

If your model's output affects what someone does, show them why. I think any engineer who wants a job with AI should be ready to explain how it works under the hood and prove it... a Random Forest plus SHAP is a pretty easy place to start!
