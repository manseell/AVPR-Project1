import cv2
import numpy as np
import math

# Checking if a detected circle is partially (or entirely) overlapping with another detected circle
def circle_overlap (circle1, circle2):
    cx1, cy1, r1 = circle1                                  # x-coordinate of the center, y-coordinate of the center and radius
    cx2, cy2, r2 = circle2                                  # x-coordinate of the center, y-coordinate of the center and radius
    distance = math.sqrt((cx2-cx1)**2 + (cy2-cy1)**2)       # Computing the distance between the center of
                                                                # two different circles (Euclidean distance)
    return distance < max(r1, r2)                           # Verifying if the 2 circles overlap


# Checking which detected circles overlap with other circles
# Where there is an overlap, only the circle with the largest radius is retained
def filter_overlapping_circles (circles):
    circles = sorted(circles, key=lambda c: c[2], reverse = True)   # Circles are sorted based on their own radius
                                                                    # Starting with the largest one and decreasing to the smallest one
    filtered = []                                           # List of filtered circles

    for i, circle1 in enumerate(circles):                   # Scrolling along all detected circles
        keep = True                                         # Boolean variable that indicates if the circle is to be inserted 
                                                                # in the "filtered" list
        for j, circle2 in enumerate(filtered):              # Scrolling along all filtered circles         
            if circle_overlap(circle1, circle2):            # Checking if a circle1 is partially (or entirely) overlapping 
                                                                # with circle2
                keep = False                                # If it's true, the variable "keep" is set as False; this means that 
                                                                # circle1 overlaps circle2, and it must be discarded
                break
        
        if keep:                                            # If circle1 does not overlap with any other circle already in the "filtered"  
            filtered.append(circle1)                              # list, then it is saved in the list
    
    return filtered

# Checking if a circle intersects with a line
def line_intersects_circle (line, circle):
    x1, y1, x2, y2 = line                                   # Co-ordinates of the points that define the line
    cx, cy, r = circle                                      # x-coordinate of the center, y-coordinate of the center and radius
    
    # Computing the distance between point and line
    A = y2 - y1
    B = x1 - x2
    C = x2*y1 - x1*y2
    dist = abs(A*cx + B*cy + C) / math.sqrt(A**2 + B**2)    # Distance between points of the line and the center of the circle
    return dist <= r                                        # Checking if the distance is minor or equal to the radius
                                                            # If the distance it's greater than the radius, the line doesn't
                                                                # intersects with the circle

# Checking which detected circles intersect at least one line
def filter_intersecting_lines (circles, lines):
    filtered = []                                           # List of filtered circles
    for circle in circles:                                  # Scrolling along all detected circles
        cx, cy, r = circle                                  # x-coordinate of the center, y-coordinate of the center and radius
        overlaps = False                                    # Boolean variable that indicates if line and circle intersect
        
        for line in lines:                                  # Scrolling along all detected lines                           
            if line_intersects_circle(line, (cx, cy, r)):   # Checking if the current line and the current circle intersect
                overlaps = True                             # If it's true, the boolean variable "overlaps" is updated as True
                break
        
        if not overlaps:                                    # If the circle doesn't intersect with any line,
            filtered.append(circle)                             # it is saved in the filtered list
        
    return filtered


# Image size
width = 958
height = 638

# Uploading the image
image = cv2.imread("Images/image7.png")
image = cv2.resize(image, (width, height))                  # Resizing the image
image_copy = image.copy()

# Pre-processing
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)              # Corventing to greyscale
blurred = cv2.GaussianBlur(gray, (7, 7), 1.3)               # Gaussian blur
edges = cv2.Canny(blurred, 0, 10)                           # Edges dectection through Canny

# Detecting circles and lines
circles = cv2.HoughCircles(edges, cv2.HOUGH_GRADIENT, dp=1, minDist=20, param1=60, param2=54, minRadius=100, maxRadius=140)
lines = cv2.HoughLinesP(edges, rho=1, theta=np.pi/180, threshold=100, minLineLength=150, maxLineGap=10)

if circles is not None:
    circles = np.round(circles[0, :]).astype("int")

    no_overlap = filter_overlapping_circles(circles)        # Filtering by discarting overlapping circles

    if lines is not None:
        lines = [line[0] for line in lines]                 # Converting lines into arrays of co-ordinates
        filtered_circles = filter_intersecting_lines(no_overlap, lines)     # Filtering by discarting circles that
                                                                                # intesects the line
    else:                                                   # If no line has been detected, there is no need to do any checking
        filtered_circles = no_overlap
    
    for circle in filtered_circles:                         # Scrolling along all filtered circles
        cx, cy, r = circle                                  # x-coordinate of the center, y-coordinate of the center and radius
        cv2.circle(image, (cx, cy), r, (0, 255, 0), 2)      # Drawing the circle
        cv2.circle(image, (cx, cy), 2, (0, 0, 255), 3)      # Drawing the center of the circle

    cv2.imshow("Filtered circles", image)   

else:
    print("No detected circle")



if lines is not None:
    for line in lines:                                              # Scrolling along all detected lines
        x1, y1, x2, y2 = line
        cv2.line(image_copy, (x1, y1), (x2, y2), (255, 0, 0), 2)    # Drawing the line

for circle in circles:                                              # Scrolling along all detected circles (no filtering)
        cx, cy, r =                                             
        cv2.circle(image_copy, (cx, cy), r, (0, 255, 0), 2)         # Drawing the circle
        cv2.circle(image_copy, (cx, cy), 2, (0, 0, 255), 3)         # Drawing the center of the circle

cv2.imshow("No filtered circles", image_copy)                   # Showing the detected circles without filtering
                                                                    # for debugging purpose
cv2.waitKey(0)
cv2.destroyAllWindows()
