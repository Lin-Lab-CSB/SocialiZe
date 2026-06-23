/**
 * Returns a value converted from pixels to millimetres based on the provided mmPerPx conversion factor.
 * The value is rounded to 2 decimal points.
 * 
 * @param pxValue The value in pixels to be converted.
 * @param mmPerPx The conversion factor from pixels to millimetres.
 * @returns The converted value in millimetres.
 */
export const pxToMm = (pxValue: number, mmPerPx: number): number => {
    return Math.round(pxValue * mmPerPx * 100) / 100;
    // return parseFloat((pxValue * mmPerPx).toPrecision(4));
}
/**
 * Returns a value converted from millimetres to pixels based on the provided mmPerPx conversion factor.
 * The value is rounded to 2 decimal points.
 * 
 * @param mxValue The value in millimetres to be converted.
 * @param mmPerPx The conversion factor from pixels to millimetres.
 * @returns The converted value in pixels.
 */
export const mmToPx = (mxValue: number, mmPerPx: number): number => {
    return Math.round(mxValue / mmPerPx * 100) / 100;
    //return parseFloat((mxValue / mmPerPx).toPrecision(4));
}