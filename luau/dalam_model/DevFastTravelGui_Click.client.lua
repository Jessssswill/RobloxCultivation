local remote = game:GetService("ReplicatedStorage"):WaitForChild("DevFastTravel")
script.Parent.HubButton.Activated:Connect(function() remote:FireServer() end)
