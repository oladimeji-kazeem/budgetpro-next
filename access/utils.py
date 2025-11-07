from django.db.models import Max
from django.db import transaction

def generate_custom_id(model_class, prefix, length=3):
    """
    Generates a custom ID (e.g., 'S001') by finding the highest existing ID 
    and incrementing it. This function should be called within a transaction 
    or locking mechanism to prevent race conditions in a production environment.
    """
    with transaction.atomic():
        # Get the field name that holds the primary key (usually 'pk' or 'id')
        id_field_name = model_class._meta.pk.name

        # Find the max ID, ensuring we only consider IDs that match the prefix format
        max_id = model_class.objects.filter(**{f'{id_field_name}__startswith': prefix}).aggregate(Max(id_field_name))[f'{id_field_name}__max']

        if max_id:
            # Extract the numeric part of the ID, increment it
            try:
                current_number = int(max_id[len(prefix):])
                next_number = current_number + 1
            except ValueError:
                # Fallback if parsing fails (shouldn't happen with strict format)
                next_number = 1 
        else:
            next_number = 1

        # Format the new ID (e.g., 'S' + '001')
        new_id = f'{prefix}{str(next_number).zfill(length)}'
        
        return new_id