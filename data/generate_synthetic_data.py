import pandas as pd
import numpy as np
import random
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_vendor_data(num_records=500):
    """Generate synthetic vendor data."""
    categories = ['Venue', 'Catering', 'Photography', 'Decor', 'Entertainment', 'Transportation', 'Attire', 'Miscellaneous']
    cities = ['Bangalore', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Pune']
    
    data = []
    for i in range(num_records):
        category = random.choice(categories)
        city = random.choice(cities)
        
        # Base cost varies by category
        base_cost = {
            'Venue': 100000,
            'Catering': 50000,
            'Photography': 40000,
            'Decor': 60000,
            'Entertainment': 30000,
            'Transportation': 15000,
            'Attire': 25000,
            'Miscellaneous': 10000
        }[category]
        
        # Add some random variance (0.8x to 1.5x of base cost)
        variance = random.uniform(0.8, 1.5)
        cost = round(base_cost * variance, 2)
        
        rating = round(random.uniform(3.0, 5.0), 1)
        
        data.append({
            'vendor_id': f'V{i:04d}',
            'category': category,
            'city': city,
            'cost': cost,
            'rating': rating
        })
        
    df = pd.DataFrame(data)
    return df

def generate_event_budgets(num_records=1000):
    """Generate historical event budget distributions."""
    event_types = ['Wedding', 'Corporate', 'Birthday', 'Anniversary']
    cities = ['Bangalore', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Pune']
    
    data = []
    for i in range(num_records):
        event_type = random.choice(event_types)
        city = random.choice(cities)
        
        # Total budget based on event type
        base_budget = {
            'Wedding': 1000000,     # ₹10L
            'Corporate': 500000,    # ₹5L
            'Birthday': 100000,     # ₹1L
            'Anniversary': 150000   # ₹1.5L
        }[event_type]
        
        total_budget = round(base_budget * random.uniform(0.5, 2.0), 2)
        
        # Simulated actual spending distribution
        venue_pct = random.uniform(0.3, 0.45)
        catering_pct = random.uniform(0.2, 0.35)
        decor_pct = random.uniform(0.1, 0.2)
        photography_pct = random.uniform(0.05, 0.15)
        
        # Normalize roughly
        total_pct = venue_pct + catering_pct + decor_pct + photography_pct
        venue_cost = (venue_pct / total_pct) * (total_budget * 0.9) # 90% of budget
        catering_cost = (catering_pct / total_pct) * (total_budget * 0.9)
        decor_cost = (decor_pct / total_pct) * (total_budget * 0.9)
        photography_cost = (photography_pct / total_pct) * (total_budget * 0.9)
        
        data.append({
            'event_id': f'E{i:05d}',
            'event_type': event_type,
            'city': city,
            'total_budget': total_budget,
            'venue_cost': round(venue_cost, 2),
            'catering_cost': round(catering_cost, 2),
            'decor_cost': round(decor_cost, 2),
            'photography_cost': round(photography_cost, 2),
            'duration_days': random.randint(1, 3)
        })
        
    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    # Ensure data directory exists
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    
    print("Generating vendor dataset...")
    vendors_df = generate_vendor_data(1000)
    vendors_file = os.path.join(os.path.dirname(__file__), 'vendors_dataset.csv')
    vendors_df.to_csv(vendors_file, index=False)
    print(f"Saved to {vendors_file}")
    
    print("Generating historical event budget dataset...")
    events_df = generate_event_budgets(2000)
    events_file = os.path.join(os.path.dirname(__file__), 'event_budgets_dataset.csv')
    events_df.to_csv(events_file, index=False)
    print(f"Saved to {events_file}")
    
    print("Data generation complete!")
