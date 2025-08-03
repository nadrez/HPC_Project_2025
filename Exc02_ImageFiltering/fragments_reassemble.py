import cv2 as cv
import sys
import numpy as np

shape_input_directory="./binary_images//"
input_directory="./bin_img_reworked/noise90/"
output_directory="./reworked_images/"
image_name="climate_changeN90"

#climate_change forests_cloudy_sky harbor_bay_sunset heart_shaped_island Lake_forest
#Planet_earth Winding_road
'''
This code reads the shape file (already present on the local machine) and the reworked image binary file (which was down
loaded from the server) and recreates a jpg image out of it. This code was done in such a way that it reworks one image
at a time. the image name is name+suffix
This code handles fragmented pictures: it reads the overall shape file, all the shape files of the fragments
and then reads each fragment, assembles them together and gets one whole picture.
N.B. make sure the memory size used in the image_read_fragment code matches the one used here. if not, change it
'''
#

text_file_image = open(shape_input_directory+image_name+"_shape.txt", "r")
shape = text_file_image.readline().split()
shape = [int(shape[0]), int(shape[1])]
text_file_image.close()

#after reading shape[1], I can then calculate how many fragments have been created
number_of_fragments=(shape[0]*shape[1]+8294399)//8294400 #+8294399 does effectively a quick math.ceil
print("number of fragments is ",number_of_fragments)
fragment_sizes= []
#I read all the shape files and build up the 'fragment size' array
for i in range(number_of_fragments):
    text_file_image = open(shape_input_directory+image_name+str(i)+"_shape"+".txt", "r")
    fragment_shape = text_file_image.readline().split()
    fragment_sizes.append(int(fragment_shape[0]))
    text_file_image.close()

print("\nTHe file size is",shape[0],"x",shape[1])
print("\nThe fragments are ",fragment_sizes)
#I open all the fragments of the file and assemble them together
size = 3
image_matrix = []



# bin_file_image = open(input_directory+image_name+"_reworked.bin", "rb")
#to assemble back the pieces of the image, I have to delete the repeated lines
#for first fragment, only the last line; intermediate fragment

for i in range(number_of_fragments):
    bin_file_image = open(input_directory + image_name + str(i) + "_reworked.bin", "rb")
    for line in range(shape[1]): #this reads the first line of any fragment, which is always black
        chunk = bin_file_image.read(size)  #and useless, generated as border during the w calculation process
    for pixel in range(1,fragment_sizes[i]-1):
            image_line = []
            black_line_flag = True
            for line in range(shape[1]):
                chunk = bin_file_image.read(size)
                pixel_list = list(chunk)
                image_line.append(pixel_list)
            image_matrix.append(image_line)
    bin_file_image.close()
img = np.array(image_matrix, dtype=np.uint8)
cv.namedWindow("Display window", cv.WINDOW_NORMAL)
print("The new dimensions are ",img.shape)
cv.imshow("Display window",img)
cv.waitKey(0)
cv.imwrite(output_directory+image_name+"_reworked_test.jpg",img)