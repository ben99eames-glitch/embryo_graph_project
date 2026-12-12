// Batch extract one Z-slice from 16-bit TIFF stacks
// Skip files ending in "masks.tif"
// Apply Fiji Brightness/Contrast -> Auto
// Save the displayed result as PNG

inputDir = getDirectory("Choose the folder containing your Z-stacks");
outputDir = getDirectory("Choose the folder to save the PNG files");

sliceNumber = getNumber("Enter the Z-slice number to extract:", 25);

fileList = getFileList(inputDir);

setBatchMode(true);

for (i = 0; i < fileList.length; i++) {

    fileName = fileList[i];

    // Check whether it is a TIFF
    isTiff = endsWith(fileName, ".tif") ||
             endsWith(fileName, ".TIF") ||
             endsWith(fileName, ".tiff") ||
             endsWith(fileName, ".TIFF");

    // Skip Cellpose mask files
    isMask = endsWith(fileName, "masks.tif") ||
             endsWith(fileName, "masks.TIF") ||
             endsWith(fileName, "masks.tiff") ||
             endsWith(fileName, "masks.TIFF");

    if (isTiff && !isMask) {

        print("Processing: " + fileName);

        // Open the original stack
        open(inputDir + fileName);

        // Make sure no ROI is active
        run("Select None");

        // Extract the desired Z slice
        run("Make Substack...", "slices=" + sliceNumber);

        // Make sure no ROI is active
        run("Select None");

        // ------------------------------------------------
        // Brightness/Contrast -> Auto
        // ------------------------------------------------

        resetMinAndMax();

        // ------------------------------------------------
        // Convert using the current display range
        // ------------------------------------------------

        run("8-bit");

        // Get filename without extension
        dot = lastIndexOf(fileName, ".");
        baseName = substring(fileName, 0, dot);

        // Save as PNG
        saveAs("PNG",
            outputDir + baseName + "_z" + sliceNumber + ".png");

        // Close extracted slice
        close();

        // Close original stack
        close();
    }
}

setBatchMode(false);

print("Finished extracting Z-slice " + sliceNumber);