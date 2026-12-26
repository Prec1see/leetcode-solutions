class Solution {
public:
    int peakIndexInMountainArray(vector<int>& arr) {
        int L=0, R=arr.size()-1, M=L+(R-L)/2;
        while(R>L){
              if(arr[M]>arr[M+1]){
            R=M;
        }
        else{
            L=M+1;
        }
        M=L+(R-L)/2;
    }
    return R;
    }
};