class Solution {
public:
    int search(vector<int>& nums, int target) {
        int L=0, R=nums.size()-1, M=L+(R-L)/2;
        while(R>L){
            if(nums[M]>nums[R]){
                L=M+1;
            }
            else{
                R=M;
            }
            M=L+(R-L)/2;
        }
        int pivot=L;
        L=0, R=nums.size()-1;
        if(target>nums[R]){
            R=pivot-1;
        }
        else if(target<nums[R]){
            L=pivot;
        }
        else{
            return R;
        }
        while (L <= R) {
        int M = L + (R - L) / 2;
        if (nums[M] == target) {
            return M;
        } else if (nums[M] < target) {
            L = M + 1;
        } else {
            R = M - 1;
        }
    }
    return -1;


    }
};