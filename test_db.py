from database.db import *

initialize_database()

# Insert
add_profile_data("employment", "status", "Student")

# Upsert
add_profile_data("employment", "status", "Self-employed")

# Retrieve
print("Employment:", get_profile_data("employment", "status"))

# Insert more data
add_profile_data("automotive", "fuel_type", "Petrol")
add_profile_data("automotive", "preferred_type", "SUV",
                 information_type="preference")

# Retrieve category
print("\nAutomotive:", get_category_data("automotive"))

# Delete
print("\nDeleted:", delete_profile_data("automotive", "fuel_type"))

# Display everything
print("\nComplete profile:", get_all_profile_data())