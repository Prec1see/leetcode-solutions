class Solution {
public:
    int findMin(vector<int>& nums) {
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
        return nums[L];
    }
};