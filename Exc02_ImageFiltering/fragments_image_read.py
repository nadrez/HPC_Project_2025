import cv2 as cv
import sys

input_directory="./images/reference/"
output_directory="./binary_images/fragments/reference/"
image_name="pexels-christian-heitz"
#climate_change forests_cloudy_sky harbor_bay_sunset heart_shaped_island Lake_forest
#Planet_earth Winding_road
'''This program reads an image (jpg, but could easily handle other formats) and saves
its metadata (rows and cols of pixel) into a txt file and the actual data of the image
as a binary file. This programs has the ability to manually set a rough maximum threshold of pixels, and therefore memory,
and then fragment the picture into chunks of maximum such dimension'''

img = cv.imread(input_directory+image_name+".jpg")
if img is None:
    sys.exit("Could not read the image.")

#I create a simple txt file that saves as strings the # of pixel in width and height
#This code makes sure to create binary files of 24300Kb or less to upload on the server
#N.B. This threshold can easily be changed
#if an image exceeds this boundary, it is fragmented in multiple parts
#my size limit is 24.3MB, which is 24883200 bytes. Given a pixel takes 3 bytes (rgb colors)
# the actual number I use as reference is 24883200/3= 8294400
# N.B: the fragmentation carries over the above and below lines when required. Why?
# in the server, to perform the 'W' we ignore the borders of the image: for fragments,
# once they are re-assembled, this creates 'skipped' lines in the middle
# of the image. Those lines are black. Adding these carry over lines, this bug is solved

first_fragment_flag=1 #this is equal 1 on first fragment, and 2 on all the other until the penultimate
#this flag is only to handle the first segment, which requires one carry over line, and all the other that require 2
fragment_sizes = []
leftover = img.shape[0]
while (img.shape[1]*leftover)>(5*8294400):
    fragment_size=(5*8294400)//img.shape[1]
    fragment_sizes.append(fragment_size+first_fragment_flag)
    leftover=leftover-fragment_size
    if first_fragment_flag==1:
        first_fragment_flag=2
if(first_fragment_flag==1): #this single condition is in case the image
    fragment_sizes.append(leftover) #is small enough to not be fragmented
else:
    fragment_sizes.append(leftover+1)

for i in range(len(fragment_sizes)):
    text_file_image = open(output_directory+image_name+str(i)+"_shape"+".txt", "w") #open
    text_file_image.write(str(fragment_sizes[i]) + " " + str(img.shape[1]) + "\n") #write shape
    text_file_image.close() #close

#I write one final shape file with total shapes
text_file_image = open(output_directory+image_name+"_shape.txt", "w") #open
text_file_image.write(str(img.shape[0]) + " " + str(img.shape[1]) + "\n") #write shape
text_file_image.close()

#Here I create the main binary file, which saves as a single long row of bytes all the
#data of the image in order
print(fragment_sizes)
offset=0
for i in range(len(fragment_sizes)):
    bin_file_image = open(output_directory+image_name+str(i)+".bin", "wb")
    for row in range(fragment_sizes[i]):
        for col in range(img.shape[1]):
            pixel_array=img[offset+row][col] #the rgb colors are saved as an array of integers of length 3
            pixel_byte_array=bytearray(pixel_array) #turns the array above into an array of bytes
            immutable_bytes = bytes(pixel_byte_array) #turns the byte array into an immutable byte
            bin_file_image.write(immutable_bytes) #writes the byte containing the data of the 3 colors of the single pixel
    bin_file_image.close()

    offset=(offset+fragment_sizes[i]-2)