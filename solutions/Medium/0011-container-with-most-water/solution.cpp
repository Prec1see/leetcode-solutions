class Solution {
public:
    int maxArea(vector<int>& height) {
        int i=0, j=height.size()-1;
        int maxarea=0;
        while(j>i){
            int h = min(height[i], height[j]);
        maxarea = max(maxarea, (j - i)*h);
        if (height[i] < height[j]) {
            i++;
        } else {
            j--;
        }
    }
    return maxarea;
}
};