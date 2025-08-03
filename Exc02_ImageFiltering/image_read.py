import cv2 as cv
import sys

input_directory="./images/reference/"
output_directory="./binary_images/reference/"
#names=["pexels-christian-heitz"]
names=["climate_change", "forests_cloudy_sky", "harbor_bay_sunset", "heart_shaped_island", "Lake_forest",
        "Planet_earth", "Winding_road"]
suffix=""

'''This program reads an image (jpg, but could easily handle other formats) and saves
its metadata (rows and cols of pixel) into a txt file and the actual data of the image
as a binary file'''



for name_image in names: #cycles through all the images of a certain kind; the image name is name+suffix
    print("I am doing ",name_image)
    img = cv.imread(input_directory + name_image+ suffix + ".jpg")
    if img is None:
        sys.exit("Could not read the image.")
    print("Size ",img.shape[0],"x",img.shape[1])
    # I create a simple txt file that saves as strings the # of pixel in width and height
    text_file_image = open(output_directory + name_image + suffix +"_shape.txt", "w")  # open
    text_file_image.write(str(img.shape[0]) + " " + str(img.shape[1]) + "\n")  # write shape
    text_file_image.close()

    # Here I create the main binary file, which saves as a single long row of bytes all the
    # data of the image in order
    bin_file_image = open(output_directory+name_image+suffix+".bin", "wb")
    for row in range(img.shape[0]):
        for col in range(img.shape[1]):
                pixel_array=img[row][col] #the rgb colors are saved as an array of integers of length 3
                pixel_byte_array=bytearray(pixel_array) #turns the array above into an array of bytes
                immutable_bytes = bytes(pixel_byte_array) #turns the byte array into an immutable byte
                bin_file_image.write(immutable_bytes) #writes the byte containing the data of the 3 colors of the single pixel
    bin_file_image.close()
    print("I completed ",name_image)