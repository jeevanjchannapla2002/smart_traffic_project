def angle_difference(t1, t2):
    diff = abs(t1 - t2)
    return min(diff, 360 - diff)

def detect_wrong_way(vehicle_heading, road_heading):
    diff = angle_difference(vehicle_heading, road_heading)

    if diff > 120:
        return True, diff
    return False, diff