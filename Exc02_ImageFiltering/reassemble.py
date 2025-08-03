import cv2 as cv
import sys
import numpy as np

shape_input_directory="./binary_images/reference/"
input_directory="./bin_img_reworked/reference/"
output_directory="./reworked_images/"
names=["climate_change", "forests_cloudy_sky", "harbor_bay_sunset", "heart_shaped_island", "Lake_forest",
        "Planet_earth", "Winding_road"]
#names=["Winding_road", "pexels-christian-heitz"]
suffix=""

'''
This code reads the shape file (already present on the local machine) and the reworked image binary file (which was down
loaded from the server) and recreates a jpg image out of it. This code was done in such a way that it reworks all images
of a certain kind. the image name is name+suffix
'''
#climate_change forests_cloudy_sky harbor_bay_sunset heart_shaped_island Lake_forest
#Planet_earth Winding_road

#
for image_name in names:
    text_file_image = open(shape_input_directory+image_name+suffix+"_shape.txt", "r")
    shape = text_file_image.readline().split()
    shape = [int(shape[0]), int(shape[1])]
    text_file_image.close()

    print("\nTHe file size is",shape[0],"x",shape[1])
    size = 3 #the number of colors, and also the size in bytes of a single pixel
    image_matrix = []

    bin_file_image = open(input_directory + image_name + suffix +"_reworked.bin", "rb")
    for pixel in range(shape[0]):
        image_line = []
        black_line_flag = True
        for line in range(shape[1]):
            chunk = bin_file_image.read(size)
            pixel_list = list(chunk)
            image_line.append(pixel_list)
        image_matrix.append(image_line)
    bin_file_image.close()
    img = np.array(image_matrix, dtype=np.uint8) #turn the matrix into a numpy array to get a valid format for opencv
    cv.imwrite(output_directory+image_name+suffix+"_reworked.jpg",img) #save the image on local device