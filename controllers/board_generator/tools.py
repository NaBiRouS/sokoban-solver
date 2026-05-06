def remove_from_priority_queue(pq, remove_element):
    temp_list = []
    # Dequeue all items and store those that are not equal to remove_element
    while not pq.empty():
        item = pq.get_nowait()  # Use get_nowait() to avoid blocking
        if item != remove_element:
            temp_list.append(item)
    # Reinsert the remaining items
    for item in temp_list:
        pq.put(item)